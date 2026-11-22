from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied,ValidationError
from django.test import TestCase
from django.urls import reverse
from .models import Site,Machine,WorkbookQARecord,AuditEvent
from .test_workbook_templates import workbook_bytes
from .workbook_services import mutate_template,latest_version,read_version,private_path,ensure_workspace
from .workbook_qa_services import start_workbook,open_workbook


class LocalWorkbookTests(TestCase):
    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory());self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('admin',password='TestPassword543!')
        self.user=U.objects.create_user('editor');self.peer=U.objects.create_user('peer');self.outside=U.objects.create_user('outside')
        self.site=Site.objects.create(name='My site');self.site.members.add(self.user,self.peer)
        self.machine=Machine.objects.create(site=self.site,name='My linac',serial='123');self.machine.users.add(self.user,self.peer)
        self.golden=mutate_template(self.admin,'add',name='Golden',frequency='monthly',data=workbook_bytes(),filename='Master.xlsx',reason='Test')
        self.master=mutate_template(self.user,'inherit',template_id=self.golden.pk,revision=1,machine_id=self.machine.pk,name='Master',reason='Test')
        self.client.force_login(self.user)
    def start(self,**kwargs):
        values={'machine_id':self.machine.pk,'source_id':latest_version(self.master).pk,'run_date':date(2026,11,20),'label':'Trial'};values.update(kwargs)
        return start_workbook(self.user,**values)
    def test_hierarchy_exact_copies_repeat_folders_and_annual(self):
        self.assertTrue(latest_version(self.golden).relative_path.startswith('GoldenTemplates/'))
        self.assertTrue(latest_version(self.master).relative_path.startswith('My site/My linac/LinacTemplates/'))
        runs=[self.start() for _ in range(3)]
        for index,run in enumerate(runs,1):
            folder='Monthly_2026_11_20'+(f'_No{index}' if index>1 else '')
            self.assertEqual(run.working_path,f'My site/My linac/2026/{folder}/QA.xlsx')
            self.assertEqual(private_path(run.working_path).read_bytes(),read_version(latest_version(self.master)))
            self.assertFalse(WorkbookQARecord.objects.filter(pk=run.pk,working_path__isnull=True).exists())
        annual=mutate_template(self.admin,'add',name='Annual',frequency='annual',data=workbook_bytes(),filename='Annual.xlsx',reason='Test')
        inherited=mutate_template(self.user,'inherit',template_id=annual.pk,revision=1,machine_id=self.machine.pk,name='Annual master',reason='Test')
        run=self.start(source_id=latest_version(inherited).pk)
        self.assertEqual(run.frequency,'annual');self.assertEqual(run.period,date(2026,1,1));self.assertIn('/Annual_2026_11_20/',run.working_path)
    def test_open_is_local_scoped_primary_editor_and_audited(self):
        run=self.start()
        with patch('qa.workbook_qa_services.os.startfile',create=True) as launch:
            open_workbook(self.user,run,'127.0.0.1');launch.assert_called_once_with(str(private_path(run.working_path)))
            for actor,address in [(self.peer,'127.0.0.1'),(self.outside,'127.0.0.1')]:
                with self.assertRaises(PermissionDenied):open_workbook(actor,run,address)
            with self.assertRaises(ValidationError):open_workbook(self.user,run,'10.0.0.2')
        self.assertTrue(AuditEvent.objects.filter(action='workbook_qa.opened').exists())
    def test_pages_generic_admin_empty_and_old_workflow_gone(self):
        url=reverse('new_workbook_qa',args=[self.machine.pk])
        self.assertContains(self.client.get(url),'Create QA Spreadsheet')
        response=self.client.post(url,{'source':latest_version(self.master).pk,'run_date':'2026-11-20','label':'HTTP'})
        self.assertEqual(response.status_code,302);self.assertIn('?created=',response.url)
        self.assertContains(self.client.get(response.url),'>Open</button>')
        run=WorkbookQARecord.objects.get()
        for tail in ['', 'read-results/','complete/']:
            self.assertEqual(self.client.get(f'/workbook-qa/{run.pk}/{tail}').status_code,404)
        self.client.force_login(self.admin);home=self.client.get(reverse('dashboard'))
        self.assertContains(home,'All Sites');self.assertEqual(list(home.context['runs']),[])
        self.assertContains(self.client.get(reverse('dashboard')+f'?linac={self.machine.pk}&year=2026'),'HTTP')
        self.assertEqual(self.client.get(url).status_code,403)
    def test_invalid_creation_audit_rollback_and_stable_renames(self):
        before=set(Path(self.storage).rglob('*.xlsx'))
        with patch('qa.workbook_qa_services.audit',side_effect=RuntimeError('audit')):
            with self.assertRaises(RuntimeError):self.start()
        self.assertFalse(WorkbookQARecord.objects.exists());self.assertEqual(set(Path(self.storage).rglob('*.xlsx')),before)
        workspace=ensure_workspace(self.machine);self.machine.name='Renamed';self.machine.save()
        self.assertEqual(ensure_workspace(self.machine).relative_folder,workspace.relative_folder)
        with self.assertRaises(ValidationError):private_path('../escape.xlsx')
        self.machine.users.remove(self.user)
        with self.assertRaises(PermissionDenied):self.start()

    def test_retired_tables_removed_but_archived_source_authorization_and_integrity_remain(self):
        from hashlib import sha256
        from django.db import connection,DatabaseError,transaction
        from django.contrib.contenttypes.models import ContentType
        from .models import LegacyWorkbookArchive
        run=self.start();data=private_path(run.working_path).read_bytes()
        archive=LegacyWorkbookArchive.objects.create(kind='revision',legacy_id=991,record=run,
            data={'id':991,'record_id':run.pk,'number':2,'relative_path':run.working_path,'sha256':sha256(data).hexdigest(),'size':len(data)})
        url=reverse('workbook_qa_download',args=[991])
        self.assertEqual(b''.join(self.client.get(url).streaming_content),data)
        self.client.force_login(self.outside);self.assertEqual(self.client.get(url).status_code,403)
        with self.assertRaises(DatabaseError),transaction.atomic():LegacyWorkbookArchive.objects.filter(pk=archive.pk).update(data={})
        tables=connection.introspection.table_names()
        for name in ['workbookqarevision','workbookimport','workbookcompletion','extractionmappingversion']:
            self.assertNotIn('qa_'+name,tables)
            self.assertFalse(ContentType.objects.filter(app_label='qa',model=name).exists())
