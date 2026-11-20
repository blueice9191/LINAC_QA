from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied,ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError,transaction
from django.test import TestCase
from django.urls import reverse
from .models import Site,Machine,WorkbookQARecord,WorkbookQARevision,AuditEvent
from .test_workbook_templates import workbook_bytes
from .workbook_services import mutate_template,latest_version,read_version,private_path
from .workbook_qa_services import start_workbook,upload_workbook


class MonthlyWorkbookTests(TestCase):
    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory());self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('run-admin',password='MonthlyRun!543')
        self.user=U.objects.create_user('run-editor',password='MonthlyRun!543')
        self.peer=U.objects.create_user('run-peer',password='MonthlyRun!543')
        self.outside=U.objects.create_user('run-outside',password='MonthlyRun!543')
        self.site=Site.objects.create(name='Assigned site');self.site.members.add(self.user,self.peer)
        self.machine=Machine.objects.create(site=self.site,name='Assigned linac',serial='RUN-1');self.machine.users.add(self.user,self.peer)
        self.hidden=Machine.objects.create(site=self.site,name='Unassigned linac',serial='RUN-2')
        self.data=workbook_bytes();self.golden=mutate_template(self.admin,'add',name='Monthly golden',frequency='monthly',data=self.data,filename='Master.xlsx',reason='Test golden')
        self.master=mutate_template(self.user,'inherit',template_id=self.golden.pk,revision=1,machine_id=self.machine.pk,name='Monthly master',reason='Test inheritance')
        self.source=latest_version(self.master);self.client.force_login(self.user)

    def start(self,**kwargs):
        values={'machine_id':self.machine.pk,'source_id':self.source.pk,'period':date(2026,11,1),'run_date':date(2026,11,3),'label':'November 3 trial'}
        values.update(kwargs);return start_workbook(self.user,**values)

    def upload(self,record,user=None,**kwargs):
        values={'record_id':record.pk,'revision':record.revision,'data':workbook_bytes('Returned'),'filename':'Returned.xlsx','reason':'Saved in Excel','excel_saved':True}
        values.update(kwargs);return upload_workbook(user or self.user,**values)

    def test_repeat_runs_copy_exact_source_and_keep_lineage_after_master_changes(self):
        first=self.start();second=self.start(run_date=date(2026,11,25),label='November 25 repeat')
        self.assertEqual(WorkbookQARecord.objects.filter(period=date(2026,11,1)).count(),2)
        self.assertNotEqual(first.pk,second.pk)
        self.assertEqual(first.source_version_id,self.source.pk)
        v=first.file_versions.get();self.assertFalse(v.returned);self.assertEqual(read_version(v),self.data)
        self.assertIn('/qa/monthly/2026-11/run-',v.relative_path)
        mutate_template(self.user,'edit',template_id=self.master.pk,revision=1,name='Updated master',data=workbook_bytes('New master'),filename='Master.xlsx',reason='Master edit')
        mutate_template(self.user,'delete',template_id=self.master.pk,revision=2,reason='Retire master',confirmed=True)
        self.assertEqual(read_version(v),self.data)
        self.assertEqual(self.client.get(reverse('workbook_qa',args=[first.pk])).status_code,200)

    def test_uploads_preserve_files_stale_saves_and_database_immutability(self):
        record=self.start();initial=record.file_versions.get();self.upload(record)
        record.refresh_from_db();latest=record.file_versions.get(number=2)
        self.assertEqual(latest.previous_id,initial.pk);self.assertTrue(latest.returned);self.assertTrue(latest.excel_saved)
        self.assertEqual(read_version(initial),self.data);self.assertEqual(record.revision,2)
        with self.assertRaises(ValidationError):self.upload(record,revision=1)
        with self.assertRaises(DatabaseError),transaction.atomic():WorkbookQARevision.objects.filter(pk=latest.pk).update(reason='tampered')
        with self.assertRaises(DatabaseError),transaction.atomic():latest.delete()
        self.assertTrue(AuditEvent.objects.filter(action='workbook_qa.uploaded',reason='Saved in Excel').exists())

    def test_assigned_peer_can_read_but_only_editor_or_admin_can_upload(self):
        record=self.start();version=record.file_versions.get()
        self.client.force_login(self.peer)
        response=self.client.get(reverse('workbook_qa',args=[record.pk]));self.assertContains(response,'read-only');self.assertNotContains(response,'Save workbook revision')
        self.assertEqual(self.client.get(reverse('workbook_qa_download',args=[version.pk])).status_code,200)
        with self.assertRaises(PermissionDenied):self.upload(record,self.peer)
        self.assertEqual(self.client.post(reverse('workbook_qa',args=[record.pk]),{}).status_code,403)
        self.upload(record,self.admin,reason='Administrator correction')

    def test_foreign_site_and_unassigned_linac_cannot_read_create_download_or_post(self):
        record=self.start();version=record.file_versions.get()
        self.client.force_login(self.outside)
        for url in [reverse('workbook_qa',args=[record.pk]),reverse('workbook_qa_download',args=[version.pk]),reverse('new_workbook_qa',args=[self.machine.pk]),reverse('dashboard')+'?linac='+str(self.machine.pk)]:
            self.assertEqual(self.client.get(url).status_code,403)
        self.assertNotContains(self.client.get(reverse('dashboard')),'Assigned linac')
        # Machine assignment without approved parent-site membership also cannot grant workbook access.
        self.machine.users.add(self.outside)
        self.assertEqual(self.client.get(reverse('workbook_qa_download',args=[version.pk])).status_code,403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('new_workbook_qa',args=[self.hidden.pk])).status_code,403)

    def test_invalid_master_and_period_selections_do_not_create_runs(self):
        with self.assertRaises(ValidationError):self.start(source_id=latest_version(self.golden).pk)
        with self.assertRaises(ValidationError):self.start(run_date=date(2026,10,31))
        mutate_template(self.user,'edit',template_id=self.master.pk,revision=1,name='New version',data=workbook_bytes('New'),filename='New.xlsx',reason='New master')
        with self.assertRaises(ValidationError):self.start()
        self.assertFalse(WorkbookQARecord.objects.exists())
        annual=mutate_template(self.admin,'add',name='Annual',frequency='annual',data=self.data,filename='Annual.xlsx',reason='Annual')
        inherited=mutate_template(self.user,'inherit',template_id=annual.pk,revision=1,machine_id=self.machine.pk,name='Annual master',reason='Annual')
        with self.assertRaises(ValidationError):self.start(source_id=latest_version(inherited).pk)

    def test_invalid_upload_and_audit_failure_roll_back_database_and_files(self):
        record=self.start();files=set(Path(self.storage).rglob('*.xlsx'));count=AuditEvent.objects.count()
        for values in [{'data':b'not excel'},{'excel_saved':False},{'reason':''}]:
            with self.assertRaises(ValidationError):self.upload(record,**values)
        with patch('qa.workbook_qa_services.audit',side_effect=RuntimeError('test audit failure')):
            with self.assertRaises(RuntimeError):self.upload(record)
            with self.assertRaises(RuntimeError):self.start(label='Rolled back')
        record.refresh_from_db();self.assertEqual(record.revision,1);self.assertEqual(record.file_versions.count(),1)
        self.assertEqual(WorkbookQARecord.objects.count(),1);self.assertEqual(AuditEvent.objects.count(),count)
        self.assertEqual(set(Path(self.storage).rglob('*.xlsx')),files)

    def test_http_month_form_upload_download_and_all_versions(self):
        url=reverse('new_workbook_qa',args=[self.machine.pk]);self.assertContains(self.client.get(url),'type="month"')
        values={'source':self.source.pk,'period':'2026-11','run_date':'2026-11-03','label':'HTTP run'}
        self.assertContains(self.client.post(url,values|{'period':'2026-13'}),'valid QA month')
        self.assertContains(self.client.post(url,values|{'run_date':'2026-12-01'}),'within the QA month')
        self.assertEqual(self.client.post(url,values).status_code,302)
        record=WorkbookQARecord.objects.get();detail=reverse('workbook_qa',args=[record.pk])
        returned=workbook_bytes('Returned HTTP')
        response=self.client.post(detail,{'revision':1,'reason':'HTTP upload','excel_saved':'on','workbook':SimpleUploadedFile('Saved.xlsx',returned)})
        self.assertEqual(response.status_code,302);self.assertContains(self.client.get(detail),'Version 2')
        version=record.file_versions.get(number=2);download=self.client.get(reverse('workbook_qa_download',args=[version.pk]))
        self.assertEqual(b''.join(download.streaming_content),returned);self.assertEqual(download['Cache-Control'],'private, no-store')
        private_path(version.relative_path).write_bytes(b'tampered')
        self.assertRedirects(self.client.get(reverse('workbook_qa_download',args=[version.pk])),detail)

    def test_retired_linac_history_readable_but_cannot_upload_or_create(self):
        record=self.start();self.machine.is_deleted=True;self.machine.save()
        self.assertEqual(self.client.get(reverse('workbook_qa',args=[record.pk])).status_code,200)
        with self.assertRaises(PermissionDenied):self.upload(record)
        with self.assertRaises(PermissionDenied):self.start()
