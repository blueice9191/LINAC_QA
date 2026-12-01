from pathlib import Path
from unittest.mock import patch
from datetime import date
from django.test import TestCase
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import DatabaseError,transaction
from django.urls import reverse
from . import test_workbook_qa as qa_fixture
from . import test_workbook_reports as report_fixture
from .models import UserPreference,WorkbookQARecord,WorkbookTemplate,WorkbookTemplateVersion,TrendReportSnapshot,SavedReportSource,AuditEvent,Machine
from .workbook_services import private_path,latest_version,read_version
from .master_workbooks import master_working
from .test_workbook_templates import workbook_bytes
from .deletion_services import delete_qa,delete_report,affected_reports,deletion_token
from .workbook_report_services import create_report


class WorkspaceFollowupTests(TestCase):
    setUp=qa_fixture.LocalWorkbookTests.setUp
    start=qa_fixture.LocalWorkbookTests.start
    def test_personal_theme_defaults_validation_and_isolation(self):
        url=reverse('user_theme');settings=reverse('accounts')
        self.assertContains(self.client.get(settings),'data-theme="charcoal"')
        for theme in ['creme','charcoal','silver']:
            self.assertEqual(self.client.post(url,{'theme':theme,'user':self.peer.pk}).status_code,302)
            self.assertEqual(UserPreference.objects.get(user=self.user).theme,theme)
            self.assertContains(self.client.get(settings),f'data-theme="{theme}"')
        self.assertFalse(UserPreference.objects.filter(user=self.peer).exists())
        self.assertEqual(self.client.post(url,{'theme':'malicious'}).status_code,400)
        self.client.force_login(self.peer);self.assertContains(self.client.get(settings),'data-theme="charcoal"')
        self.client.logout();self.assertEqual(self.client.post(url,{'theme':'creme'}).status_code,302)
    def test_master_open_saved_edits_snapshot_before_new_qa(self):
        first=self.start();original=read_version(latest_version(self.master))
        master,path,old=master_working(self.user,self.master.pk)
        with patch('qa.workbook_qa_services.os.startfile',create=True) as launch:
            response=self.client.post(reverse('master_open',args=[master.pk]),{'site':self.site.pk,'linac':self.machine.pk})
            self.assertEqual(response.status_code,302);launch.assert_called_once_with(str(path))
        saved=workbook_bytes('Saved master');path.write_bytes(saved)
        second=self.start();self.assertNotEqual(first.source_version_id,second.source_version_id)
        self.assertEqual(private_path(first.working_path).read_bytes(),original)
        self.assertEqual(private_path(second.working_path).read_bytes(),saved)
        self.assertEqual(read_version(old),original)
        response=self.client.get(reverse('master_download',args=[master.pk]))
        self.assertEqual(b''.join(response.streaming_content),saved)
        self.client.force_login(self.outside)
        for name in ['master_open','master_download']:
            method=self.client.post if name=='master_open' else self.client.get
            self.assertEqual(method(reverse(name,args=[master.pk])).status_code,403)
    def test_failed_template_mutation_removes_nested_snapshot_files(self):
        from .workbook_services import mutate_template
        master,path,version=master_working(self.user,self.master.pk)
        path.write_bytes(workbook_bytes('Changed in Excel'))
        before=set(Path(self.storage).rglob('*.xlsx'))
        with patch('qa.workbook_services.audit',side_effect=RuntimeError('audit')):
            with self.assertRaises(RuntimeError):mutate_template(self.user,'duplicate',template_id=master.pk,revision=master.revision,name='Failed duplicate',reason='Test')
        self.assertEqual(set(Path(self.storage).rglob('*.xlsx')),before)
        self.assertEqual(master.versions.count(),1)
        run=self.start();self.assertEqual(private_path(run.working_path).read_bytes(),path.read_bytes())

    def test_master_toolbar_has_open_download_in_order_and_no_row_link(self):
        response=self.client.get(reverse('templates')+f'?site={self.site.pk}&linac={self.machine.pk}&template={self.master.pk}')
        html=response.content.decode();toolbar=html.split('aria-label="Selected template actions"')[1].split('</div>')[0]
        self.assertLess(toolbar.index('>Edit</a>'),toolbar.index('>Open</button>'))
        self.assertLess(toolbar.index('>Open</button>'),toolbar.index('>Download</a>'))
        self.assertLess(toolbar.index('>Download</a>'),toolbar.index('>Delete</a>'))
        self.assertNotIn('workbook-download',html.split('data-template-selection')[1].split('</form>')[0])
    def test_twelve_at_a_time_admin_tree_and_admin_open(self):
        runs=[self.start(label=f'QA {i:02}') for i in range(25)]
        url=reverse('dashboard')
        response=self.client.get(url);self.assertEqual(len(response.context['runs']),12);self.assertTrue(response.context['has_more'])
        self.assertEqual(response.context['runs'][0].pk,runs[-1].pk)
        response=self.client.get(url+'?take=24');self.assertEqual(len(response.context['runs']),24);self.assertTrue(response.context['has_more'])
        response=self.client.get(url+'?take=36');self.assertEqual(len(response.context['runs']),25);self.assertFalse(response.context['has_more'])
        self.client.force_login(self.admin);response=self.client.get(url)
        self.assertContains(response,'All Sites');self.assertEqual(response.context['runs'],[])
        self.assertEqual(len(self.client.get(url+f'?linac={self.machine.pk}').context['runs']),12)
        with patch('qa.workbook_qa_services.os.startfile',create=True) as launch:
            self.assertEqual(self.client.post(reverse('workbook_qa_open',args=[runs[0].pk])).status_code,302);launch.assert_called_once()
    def test_whole_tree_copy_includes_unregistered_files_and_refuses_overwrite(self):
        from tempfile import TemporaryDirectory
        from .storage_relocation import copy_tree_verified
        with TemporaryDirectory() as src,TemporaryDirectory() as dest:
            source=Path(src);target=Path(dest);(source/'empty').mkdir();(source/'note.txt').write_text('Keep me')
            manifest=copy_tree_verified(source,target)
            self.assertEqual(len(manifest),1);self.assertTrue((target/'empty').is_dir());self.assertEqual((target/'note.txt').read_text(),'Keep me')
            (target/'note.txt').write_text('Different')
            with self.assertRaises(ValidationError):copy_tree_verified(source,target)


class DeletionAndSelectionTests(TestCase):
    setUp=report_fixture.SavedWorkbookReportTests.setUp
    run_copy=report_fixture.SavedWorkbookReportTests.run_copy
    report=report_fixture.SavedWorkbookReportTests.report
    def test_run_selection_and_admin_reports_and_scope(self):
        first=self.run_copy();second=self.run_copy(day=25)
        report=self.report(included_runs=[second.pk]);self.assertEqual([r['id'] for r in report.payload['runs']],[second.pk])
        self.assertEqual(report.payload['selection']['excluded'],[first.pk])
        self.assertEqual(self.report(included_runs=[]).payload['runs'],[])
        with self.assertRaises(ValidationError):self.report(included_runs=[999999])
        report=create_report(self.admin,use_current_tracking=False,machine_id=self.machine.pk,from_month=date(2026,11,1),to_month=date(2026,11,1),sections=[],included_runs=[first.pk])
        self.assertEqual(report.created_by_id,self.admin.pk)
        self.client.force_login(self.user);url=reverse('workbook_trend_choose',args=[self.machine.pk])
        response=self.client.get(url+'?from_month=2026-11&to_month=2026-11')
        self.assertEqual(set(response.context['form'].initial['included_runs']),{first.pk,second.pk})
        response=self.client.post(url,{'from_month':'2026-11','to_month':'2026-11','included_runs':[first.pk]})
        self.assertEqual(response.status_code,302)
        self.assertEqual(TrendReportSnapshot.objects.latest('pk').payload['selection']['included'],[first.pk])
    def test_qa_delete_cascades_reports_from_other_authors_but_keeps_other_working_qa(self):
        first=self.run_copy();second=self.run_copy(day=25,user=self.peer);report=self.report()
        other=create_report(self.admin,use_current_tracking=False,machine_id=self.machine.pk,from_month=date(2026,11,1),to_month=date(2026,11,1),sections=[])
        paths=[private_path(s.relative_path) for s in SavedReportSource.objects.all()];working=private_path(first.working_path)
        token=deletion_token(first,affected_reports(first))
        with self.assertRaises(PermissionDenied):delete_qa(self.peer,first.pk,confirmed=True,token=token)
        with self.assertRaises(ValidationError):delete_qa(self.user,first.pk,confirmed=False,token=token)
        self.client.force_login(self.user);response=self.client.get(reverse('workbook_qa_delete',args=[first.pk]))
        self.assertContains(response,f'Report {other.pk}')
        with self.captureOnCommitCallbacks(execute=True):delete_qa(self.user,first.pk,confirmed=True,token=token)
        self.assertFalse(WorkbookQARecord.objects.filter(pk=first.pk).exists());self.assertFalse(TrendReportSnapshot.objects.exists());self.assertFalse(SavedReportSource.objects.exists())
        self.assertFalse(working.exists());self.assertTrue(private_path(second.working_path).is_file());self.assertTrue(all(not p.exists() for p in paths))
        self.assertTrue(AuditEvent.objects.filter(action='workbook_qa.deleted').exists())
    def test_stale_confirmation_and_failed_audit_restore_files_and_data(self):
        first=self.run_copy();old_token=deletion_token(first,affected_reports(first));report=self.report()
        with self.assertRaises(ValidationError):delete_qa(self.user,first.pk,confirmed=True,token=old_token)
        paths=[private_path(first.working_path)]+[private_path(s.relative_path) for s in SavedReportSource.objects.all()]
        originals={str(p):p.read_bytes() for p in paths}
        with patch('qa.deletion_services.audit',side_effect=RuntimeError('audit')):
            with self.assertRaises(RuntimeError):delete_qa(self.user,first.pk,confirmed=True,token=deletion_token(first,affected_reports(first)))
        self.assertTrue(WorkbookQARecord.objects.filter(pk=first.pk).exists());self.assertTrue(TrendReportSnapshot.objects.filter(pk=report.pk).exists())
        self.assertEqual({str(p):p.read_bytes() for p in paths},originals)
    def test_owner_report_delete_only_and_guard_restored(self):
        self.run_copy();owned=self.report();other=create_report(self.admin,use_current_tracking=False,machine_id=self.machine.pk,from_month=date(2026,11,1),to_month=date(2026,11,1),sections=[])
        with self.assertRaises(PermissionDenied):delete_report(self.admin,owned.pk,confirmed=True)
        with self.assertRaises(ValidationError):delete_report(self.user,owned.pk,confirmed=False)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('workbook_report_delete',args=[other.pk])).status_code,403)
        with self.captureOnCommitCallbacks(execute=True):delete_report(self.user,owned.pk,confirmed=True)
        self.assertFalse(TrendReportSnapshot.objects.filter(pk=owned.pk).exists());self.assertTrue(TrendReportSnapshot.objects.filter(pk=other.pk).exists())
        with self.assertRaises(DatabaseError),transaction.atomic():TrendReportSnapshot.objects.filter(pk=other.pk).delete()
    def test_admin_can_delete_any_qa_and_workbook_lock_rolls_back(self):
        record=self.run_copy();self.report();working=private_path(record.working_path);original_replace=Path.replace
        def locked(path,target):
            if path==working:raise PermissionError('Excel lock')
            return original_replace(path,target)
        with patch.object(Path,'replace',locked):
            with self.assertRaises(ValidationError):delete_qa(self.admin,record.pk,confirmed=True,token=deletion_token(record,affected_reports(record)))
        self.assertTrue(working.is_file());self.assertTrue(TrendReportSnapshot.objects.exists())
        with self.captureOnCommitCallbacks(execute=True):delete_qa(self.admin,record.pk,confirmed=True,token=deletion_token(record,affected_reports(record)))
        self.assertFalse(WorkbookQARecord.objects.filter(pk=record.pk).exists())

    def test_qa_purge_does_not_remove_unrelated_archived_mapping(self):
        from .models import LegacyWorkbookArchive
        record=self.run_copy()
        unrelated=LegacyWorkbookArchive.objects.create(kind='mapping',legacy_id=777,data={'catalog':{'groups':[]}})
        owned=LegacyWorkbookArchive.objects.create(kind='mapping',legacy_id=888,data={'catalog':{'groups':[]}})
        LegacyWorkbookArchive.objects.create(kind='import',legacy_id=990,record=record,data={'mapping_id':888})
        with self.captureOnCommitCallbacks(execute=True):delete_qa(self.user,record.pk,confirmed=True,token=deletion_token(record,affected_reports(record)))
        self.assertTrue(LegacyWorkbookArchive.objects.filter(pk=unrelated.pk).exists())
        self.assertFalse(LegacyWorkbookArchive.objects.filter(pk=owned.pk).exists())
