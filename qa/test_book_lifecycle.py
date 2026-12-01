from copy import deepcopy
from io import StringIO
from pathlib import Path
import stat
from unittest.mock import patch
from django.test import TestCase,Client
from django.urls import reverse
from django.core.exceptions import ValidationError,PermissionDenied
from django.core.management import call_command
from .test_workbook_qa import LocalWorkbookTests
from .test_workbook_reports import SavedWorkbookReportTests
from .models import QABook,WorkbookQARecord,AuditEvent,WorkbookTemplate,TrendReportSnapshot,SavedReportSource
from .workbook_services import private_path,latest_version,read_version,set_template_active
from .workbook_qa_services import start_workbook
from .workbook_qa_views import qa_sources
from .book_lifecycle import rename_book,delete_book,deletion_preview,authorize_book
from .book_services import create_book

class BookLifecycleTests(TestCase):
    setUp=LocalWorkbookTests.setUp
    start=LocalWorkbookTests.start
    def test_rename_preserves_nested_bytes_mtime_paths_and_rejects_duplicates_stale_busy(self):
        run=self.start();book=run.book;root=private_path(book.relative_folder);old=private_path(run.working_path);data=old.read_bytes();mtime=old.stat().st_mtime_ns
        nested=root/'attachments'/'extra';nested.mkdir(parents=True);(nested/'note.txt').write_text('Keep this')
        rename_book(self.user,book.pk,label='2026 Follow-up',revision=1);book.refresh_from_db();run.refresh_from_db()
        self.assertFalse(root.exists());self.assertTrue(run.working_path.startswith(book.relative_folder+'/'))
        self.assertEqual(private_path(run.working_path).read_bytes(),data);self.assertEqual(private_path(run.working_path).stat().st_mtime_ns,mtime)
        self.assertEqual((private_path(book.relative_folder)/'attachments/extra/note.txt').read_text(),'Keep this')
        with self.assertRaises(ValidationError):rename_book(self.user,book.pk,label='Stale',revision=1)
        create_book(self.user,self.machine.pk,'Existing')
        with self.assertRaises(ValidationError):rename_book(self.user,book.pk,label='existing',revision=book.revision)
        with patch('qa.book_lifecycle.assert_closed',side_effect=ValidationError('busy')):
            with self.assertRaises(ValidationError):rename_book(self.user,book.pk,label='Busy',revision=book.revision)
        with self.assertRaises(PermissionDenied):rename_book(self.peer,book.pk,label='Not owner',revision=book.revision)
        with patch('qa.book_lifecycle.audit',side_effect=RuntimeError('audit failure')):
            with self.assertRaises(RuntimeError):rename_book(self.user,book.pk,label='Rollback',revision=book.revision)
        book.refresh_from_db();run.refresh_from_db();self.assertEqual(book.label,'2026 Follow-up');self.assertEqual(private_path(run.working_path).read_bytes(),data)
    def test_creator_delete_policy_and_stale_file_inventory(self):
        run=self.start();book=run.book
        with self.assertRaises(PermissionDenied):authorize_book(self.peer,book,delete=True)
        preview=deletion_preview(book);(private_path(book.relative_folder)/'added.txt').write_text('new')
        with self.assertRaises(ValidationError):delete_book(self.user,book.pk,confirmed=True,token=preview['token'])
        other=start_workbook(self.peer,machine_id=self.machine.pk,source_id=latest_version(self.master).pk,book_id=book.pk,run_date=run.run_date,label='Other editor')
        with self.assertRaises(PermissionDenied):authorize_book(self.user,book,delete=True)
        authorize_book(self.user,book);authorize_book(self.admin,book,delete=True)
        response=self.client.get(reverse('dashboard')+f'?linac={self.machine.pk}&book={book.pk}');self.assertFalse(response.context['selected_book'].can_delete);self.assertTrue(response.context['selected_book'].can_edit)
        protected=Client(enforce_csrf_checks=True);protected.force_login(self.admin)
        self.assertEqual(protected.post(reverse('qa_book_delete',args=[book.pk]),{'confirm':'on','token':'bad'}).status_code,403)
    def test_stale_confirmation_refreshes_impact_and_requires_new_checkbox(self):
        book=create_book(self.user,self.machine.pk,'Empty')
        url=reverse('qa_book_delete',args=[book.pk]);response=self.client.get(url);old=response.context['preview']['token']
        root=private_path(book.relative_folder);(root/'late.txt').write_text('New file after preview')
        response=self.client.post(url,{'token':old,'confirm':'on'})
        self.assertEqual(response.status_code,200);fresh=response.context['form']['token'].value();self.assertNotEqual(fresh,old);self.assertFalse(response.context['form']['confirm'].value())
        with self.captureOnCommitCallbacks(execute=True):response=self.client.post(url,{'token':fresh,'confirm':'on'})
        self.assertEqual(response.status_code,302);self.assertFalse(root.exists())
        with self.assertRaises(ValidationError):rename_book(self.user,book.pk,label='Gone',revision=1)
        with self.assertRaises(ValidationError):delete_book(self.user,book.pk,confirmed=True,token=fresh)
    def test_activation_picker_direct_service_stale_status_and_defaults(self):
        run=self.start();original=private_path(run.working_path).read_bytes();self.assertTrue(self.master.is_active)
        url=reverse('template_activation',args=[self.master.pk])
        self.assertEqual(self.client.post(url,{'revision':1,'active':'off'}).status_code,302)
        self.master.refresh_from_db();self.assertFalse(self.master.is_active);self.assertFalse(qa_sources(self.machine).exists())
        with self.assertRaises(ValidationError):self.start()
        self.assertTrue(self.client.get(reverse('qa_book_new_qa',args=[run.book_id,'monthly'])).context['no_sources'])
        self.client.post(url,{'revision':1,'active':'on'});self.master.refresh_from_db();self.assertFalse(self.master.is_active)
        response=self.client.get(reverse('templates')+f'?site={self.site.pk}&linac={self.machine.pk}&template={self.master.pk}');self.assertContains(response,'Deactivated');self.assertContains(response,'>Activate</button>')
        self.client.post(url,{'revision':self.master.revision,'active':'on'});self.master.refresh_from_db();self.assertTrue(self.master.is_active)
        self.assertEqual(private_path(run.working_path).read_bytes(),original);self.assertTrue(qa_sources(self.machine).exists())
        self.client.force_login(self.outside);self.assertEqual(self.client.post(url,{'revision':self.master.revision,'active':'off'}).status_code,403)
        self.assertEqual(self.client.get(reverse('dashboard')).context['selected_machine'],None)
        self.client.force_login(self.user);self.assertEqual(self.client.get(reverse('dashboard')).context['selected_machine'],self.machine.pk)

class BookLifecycleReportTests(TestCase):
    setUp=SavedWorkbookReportTests.setUp
    run_copy=SavedWorkbookReportTests.run_copy
    report=SavedWorkbookReportTests.report
    def test_rename_preserves_frozen_reports_and_busy_delete_or_audit_failure_restores_all(self):
        run=self.run_copy();book=run.book;report=self.report();payload=deepcopy(report.payload);sources=list(SavedReportSource.objects.all());saved=[read_version(s) for s in sources]
        rename_book(self.user,book.pk,label='Renamed',revision=book.revision);book.refresh_from_db();run.refresh_from_db();report.refresh_from_db()
        self.assertEqual(report.payload,payload);self.assertEqual([read_version(s) for s in sources],saved)
        token=deletion_preview(book)['token'];root=private_path(book.relative_folder)
        with patch('qa.book_lifecycle.assert_closed',side_effect=ValidationError('busy')):
            with self.assertRaises(ValidationError):delete_book(self.user,book.pk,confirmed=True,token=token)
        with patch('qa.book_lifecycle.audit',side_effect=RuntimeError('audit fail')):
            with self.assertRaises(RuntimeError):delete_book(self.user,book.pk,confirmed=True,token=token)
        self.assertTrue(root.is_dir());self.assertTrue(WorkbookQARecord.objects.filter(pk=run.pk).exists());self.assertTrue(TrendReportSnapshot.objects.filter(pk=report.pk).exists())
        self.assertEqual([read_version(s) for s in sources],saved)
    def test_delete_erases_unmanaged_nested_files_and_cross_author_reports_keeps_unrelated(self):
        run=self.run_copy();book=run.book;own=self.report(included_runs=[run.pk]);root=private_path(book.relative_folder)
        from .workbook_report_services import create_report
        from datetime import date
        other_report=create_report(self.admin,use_current_tracking=False,machine_id=self.machine.pk,from_month=date(2026,11,1),to_month=date(2026,11,1),sections=[],included_runs=[run.pk])
        unrelated_book=create_book(self.peer,self.machine.pk,'Unrelated')
        unrelated=start_workbook(self.peer,machine_id=self.machine.pk,source_id=latest_version(self.master).pk,book_id=unrelated_book.pk,run_date=date(2026,11,10),label='Unrelated')
        extra=root/'extras'/'nested';extra.mkdir(parents=True);(extra/'file.txt').write_text('Delete too');readonly=extra/'readonly.txt';readonly.write_text('Delete readonly');readonly.chmod(stat.S_IREAD)
        preview=deletion_preview(book);self.assertEqual({r.pk for r in preview['reports']},{own.pk,other_report.pk})
        with self.captureOnCommitCallbacks(execute=True):result=delete_book(self.user,book.pk,confirmed=True,token=preview['token'])
        self.assertFalse(result['pending']);self.assertFalse(root.exists());self.assertFalse(QABook.objects.filter(pk=book.pk).exists());self.assertFalse(TrendReportSnapshot.objects.exists());self.assertFalse(SavedReportSource.objects.exists())
        self.assertTrue(private_path(unrelated.working_path).is_file());self.assertTrue(WorkbookQARecord.objects.filter(pk=unrelated.pk).exists())
    def test_pending_cleanup_can_be_safely_retried_only_after_committed_delete_audit(self):
        run=self.run_copy();book=run.book;pk=book.pk;token=deletion_preview(book)['token']
        with self.assertLogs('qa.book_lifecycle',level='ERROR'),patch('qa.deletion_services.FileJournal.finish',side_effect=OSError('busy cleanup')):
            with self.captureOnCommitCallbacks(execute=True):result=delete_book(self.user,pk,confirmed=True,token=token)
        self.assertTrue(result['pending']);self.assertFalse(QABook.objects.filter(pk=pk).exists())
        output=StringIO();call_command('retry_book_file_cleanup',book=pk,stdout=output)
        self.assertIn('1 committed book cleanup',output.getvalue())
