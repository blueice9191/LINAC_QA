from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError, transaction
from django.test import TestCase
from django.urls import reverse
from .models import Site, Machine, WorkbookTemplate, WorkbookTemplateVersion, AuditEvent
from .workbook_services import (mutate_template, latest_version, read_version, ensure_workspace,
                                 private_path, permitted_machines, validate_workbook)


def workbook_bytes(label='Initial'):
    data=BytesIO()
    with ZipFile(data,'w') as archive:
        archive.writestr('[Content_Types].xml','<Types/>')
        archive.writestr('_rels/.rels','<Relationships/>')
        archive.writestr('xl/_rels/workbook.xml.rels','<Relationships><Relationship Id="sheet1" Target="worksheets/sheet1.xml"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml','<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData/></worksheet>')
        archive.writestr('xl/workbook.xml',f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="{label}" sheetId="1" r:id="sheet1"/></sheets></workbook>')
    return data.getvalue()


class WorkbookTemplateTests(TestCase):
    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('template-admin',password='TemplateTest!598')
        self.user=U.objects.create_user('template-user',password='TemplateTest!598')
        self.other=U.objects.create_user('template-other',password='TemplateTest!598')
        self.site=Site.objects.create(name='Assigned site');self.site.members.add(self.user)
        self.foreign_site=Site.objects.create(name='Hidden site')
        self.machine=Machine.objects.create(site=self.site,name='Assigned linac',serial='101');self.machine.users.add(self.user)
        self.unassigned=Machine.objects.create(site=self.site,name='Unassigned linac',serial='102')
        self.foreign=Machine.objects.create(site=self.foreign_site,name='Hidden linac',serial='103');self.foreign.users.add(self.user)
        self.data=workbook_bytes()
        self.golden=mutate_template(self.admin,'add',name='Monthly golden',frequency='monthly',data=self.data,filename='Monthly.xlsx',reason='Test source')
        self.url=reverse('templates');self.client.force_login(self.user)

    def inherit(self,user=None,machine=None):
        self.golden.refresh_from_db()
        return mutate_template(user or self.user,'inherit',template_id=self.golden.pk,revision=self.golden.revision,
            machine_id=(machine or self.machine).pk,name='Monthly linac master',reason='Initial inheritance')

    def test_site_machine_lists_and_direct_requests_are_scoped(self):
        self.inherit();hidden=self.inherit(self.admin,self.foreign)
        page=self.client.get(self.url)
        self.assertContains(page,'Assigned site');self.assertContains(page,'Assigned linac')
        self.assertNotContains(page,'Hidden site');self.assertNotContains(page,'Hidden linac');self.assertNotContains(page,'Unassigned linac')
        self.assertNotContains(page,'Add golden template')
        for query in [f'?site={self.foreign_site.pk}',f'?site={self.site.pk}&linac={self.unassigned.pk}',f'?action=edit&record={hidden.pk}']:
            self.assertEqual(self.client.get(self.url+query).status_code,403)
        self.assertEqual(self.client.get(reverse('workbook_download',args=[latest_version(hidden).pk])).status_code,403)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(self.url),'Hidden site')
        self.assertContains(self.client.get(self.url+f'?site={self.site.pk}'),'Unassigned linac')

    def test_inherit_copies_exact_bytes_and_golden_edits_do_not_change_copy(self):
        local=self.inherit();version=latest_version(local)
        self.assertEqual(read_version(version),self.data)
        self.assertEqual(local.source_version_id,latest_version(self.golden).pk)
        replacement=workbook_bytes('Changed')
        with self.captureOnCommitCallbacks(execute=True):
            mutate_template(self.admin,'edit',template_id=self.golden.pk,revision=1,name='Monthly golden',data=replacement,filename='New.xlsx',reason='New source')
        self.assertEqual(read_version(version),self.data)
        self.assertEqual(read_version(latest_version(self.golden)),replacement)
        self.assertEqual(self.golden.versions.count(),2)
        self.assertEqual(len(list(Path(self.storage).rglob('*.xlsx'))),3)

    def test_regular_cannot_add_edit_copy_or_delete_golden_or_inherit_foreign(self):
        for action in ['edit','duplicate','delete']:
            with self.assertRaises(PermissionDenied):
                mutate_template(self.user,action,template_id=self.golden.pk,revision=1,name='Forged',reason='Forged',confirmed=True)
        with self.assertRaises(PermissionDenied):
            mutate_template(self.user,'add',name='Forged',frequency='annual',data=self.data,filename='x.xlsx',reason='Forged')
        with self.assertRaises(PermissionDenied):self.inherit(machine=self.unassigned)
        with self.assertRaises(PermissionDenied):self.inherit(machine=self.foreign)
        self.assertEqual(WorkbookTemplate.objects.count(),1)

    def test_duplicate_edit_confirmed_delete_and_stale_form(self):
        local=self.inherit();old=latest_version(local)
        duplicate=mutate_template(self.user,'duplicate',template_id=local.pk,revision=1,name='Spare monthly',reason='Backup master')
        self.assertEqual(read_version(latest_version(duplicate)),self.data)
        mutate_template(self.user,'edit',template_id=local.pk,revision=1,name='Edited master',data=workbook_bytes('Edited'),filename='Edited.xlsx',reason='Local update')
        self.assertEqual(read_version(old),self.data)
        with self.assertRaises(ValidationError):
            mutate_template(self.user,'edit',template_id=local.pk,revision=1,name='Stale',reason='Stale')
        with self.assertRaises(ValidationError):
            mutate_template(self.user,'delete',template_id=local.pk,revision=2,reason='Remove',confirmed=False)
        mutate_template(self.user,'delete',template_id=local.pk,revision=2,reason='Remove',confirmed=True)
        local.refresh_from_db();self.assertTrue(local.is_deleted)
        self.assertEqual(local.versions.count(),2);self.assertTrue(private_path(old.relative_path).is_file())
        self.assertEqual(self.client.get(reverse('workbook_download',args=[old.pk])).status_code,403)
        self.assertEqual(read_version(latest_version(duplicate)),self.data)
        self.assertTrue(AuditEvent.objects.filter(action='workbook_template.delete').exists() or AuditEvent.objects.filter(action='workbook_template.deleted').exists())

    def test_form_inheritance_upload_and_download(self):
        page=self.client.get(self.url+f'?action=inherit&record={self.golden.pk}')
        self.assertContains(page,'Assigned site / Assigned linac');self.assertNotContains(page,'Hidden linac')
        response=self.client.post(self.url+f'?action=inherit&record={self.golden.pk}',
            {'name':'Monthly master','machine':self.machine.pk,'revision':1,'reason':'Inherit'})
        self.assertEqual(response.status_code,302)
        local=WorkbookTemplate.objects.get(machine=self.machine)
        query=f'?action=edit&record={local.pk}'
        replacement=workbook_bytes('Uploaded')
        response=self.client.post(self.url+query,{'name':'Monthly revised','revision':1,'reason':'Uploaded revision',
            'workbook':SimpleUploadedFile('Revised.xlsx',replacement)})
        self.assertEqual(response.status_code,302)
        download=self.client.get(reverse('workbook_download',args=[latest_version(local).pk]))
        self.assertEqual(b''.join(download.streaming_content),replacement)
        self.assertEqual(download['Cache-Control'],'private, no-store')

    def test_versions_are_immutable_and_invalid_upload_is_atomic(self):
        version=latest_version(self.golden)
        with self.assertRaises(DatabaseError),transaction.atomic():
            WorkbookTemplateVersion.objects.filter(pk=version.pk).update(sha256='forged')
        count=AuditEvent.objects.count()
        with self.assertRaises(ValidationError):
            mutate_template(self.admin,'edit',template_id=self.golden.pk,revision=1,name='Wrong',data=b'not excel',filename='x.xlsx',reason='Invalid')
        self.golden.refresh_from_db();self.assertEqual(self.golden.name,'Monthly golden');self.assertEqual(self.golden.revision,1)
        self.assertEqual(AuditEvent.objects.count(),count)
        self.assertEqual(len(list(Path(self.storage).rglob('*.xlsx'))),1)

    def test_private_paths_and_folder_collisions_and_stability(self):
        with self.assertRaises(ValidationError):private_path('../outside.xlsx')
        self.site.name='A/B';self.site.save();self.machine.name='CON';self.machine.save()
        first=ensure_workspace(self.machine)
        site2=Site.objects.create(name='A\\B');machine2=Machine.objects.create(site=site2,name='CON',serial='202')
        second=ensure_workspace(machine2)
        self.assertNotEqual(first.relative_folder.casefold(),second.relative_folder.casefold())
        self.assertTrue(private_path(first.relative_folder).is_dir())
        self.machine.name='Renamed';self.machine.save()
        self.assertEqual(ensure_workspace(self.machine).relative_folder,first.relative_folder)

    def test_tampered_files_and_invalid_packages_are_not_accepted(self):
        version=latest_version(self.golden);private_path(version.relative_path).write_bytes(b'changed outside app')
        with self.assertRaises(ValidationError):read_version(version)
        for filename,data in [('x.xlsm',self.data),('x.xlsx',b'bad archive')]:
            with self.assertRaises(ValidationError):validate_workbook(data,filename)
        malicious=BytesIO()
        with ZipFile(malicious,'w') as archive:
            archive.writestr('[Content_Types].xml','<Types/>');archive.writestr('xl/workbook.xml','<workbook/>');archive.writestr('../outside','x')
        with self.assertRaises(ValidationError):validate_workbook(malicious.getvalue(),'x.xlsx')

    def test_forged_forms_cannot_delete_without_confirmation_or_select_foreign_linac(self):
        local=self.inherit()
        response=self.client.post(self.url+f'?action=delete&record={local.pk}',{'revision':1,'reason':'Forged'})
        self.assertContains(response,'This field is required')
        local.refresh_from_db();self.assertFalse(local.is_deleted)
        response=self.client.post(self.url+f'?action=inherit&record={self.golden.pk}',{'revision':1,'name':'Forbidden','machine':self.foreign.pk,'reason':'Forged'})
        self.assertEqual(response.status_code,200);self.assertFalse(WorkbookTemplate.objects.filter(machine=self.foreign).exists())
