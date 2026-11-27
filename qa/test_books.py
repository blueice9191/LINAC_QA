from datetime import date
from pathlib import Path,PurePosixPath
from tempfile import TemporaryDirectory
from unittest.mock import patch
from hashlib import sha256
from django.test import TestCase,Client
from django.urls import reverse
from django.core.exceptions import ValidationError,PermissionDenied
from .test_workbook_qa import LocalWorkbookTests
from .test_workbook_templates import workbook_bytes
from .models import QABook,WorkbookQARecord,WorkbookTemplateVersion,SavedReportSource
from .book_services import create_book
from .book_storage import reorganize_books
from .workbook_services import private_path,mutate_template,latest_version

class BookManagementTests(TestCase):
    setUp=LocalWorkbookTests.setUp
    start=LocalWorkbookTests.start
    def test_custom_empty_books_validation_scope_and_rollback(self):
        book=create_book(self.user,self.machine.pk,'2026 — Follow-up')
        second=create_book(self.user,self.machine.pk,'2026')
        self.assertNotEqual(book.pk,second.pk);self.assertTrue(private_path(book.relative_folder).is_dir())
        response=self.client.get(reverse('dashboard')+f'?linac={self.machine.pk}&book={book.pk}')
        self.assertEqual(response.context['selected_book'],book);self.assertContains(response,'0 displayed')
        for label in ['2026','2026 — follow-up','../escape','CON','LinacTemplates']:
            with self.assertRaises(ValidationError):create_book(self.user,self.machine.pk,label)
        with self.assertRaises(PermissionDenied):create_book(self.outside,self.machine.pk,'Outside')
        with patch('qa.book_services.audit',side_effect=RuntimeError('audit')):
            with self.assertRaises(RuntimeError):create_book(self.user,self.machine.pk,'Rollback')
        self.assertFalse(QABook.objects.filter(label='Rollback').exists());self.assertFalse(private_path(str(PurePosixPath(book.relative_folder).parent)+'/Rollback').exists())
        protected=Client(enforce_csrf_checks=True);protected.force_login(self.user)
        self.assertEqual(protected.post(reverse('qa_book_add',args=[self.machine.pk]),{'label':'Blocked'}).status_code,403)
    def test_book_monthly_single_multiple_missing_source_and_dates(self):
        book=create_book(self.user,self.machine.pk,'2026 Follow-up');url=reverse('qa_book_new_qa',args=[book.pk,'monthly'])
        response=self.client.get(url);self.assertEqual(response.context['form'].fields['source'].widget.input_type,'hidden')
        response=self.client.post(url,{'month':'2026-11','run_date':'2026-11-23'})
        self.assertEqual(response.status_code,302);run=WorkbookQARecord.objects.get(book=book)
        self.assertTrue(run.working_path.startswith(book.relative_folder+'/Monthly_2026_11_23/'))
        response=self.client.post(url,{'month':'2026-10','run_date':'2026-11-23'})
        self.assertEqual(response.status_code,200);self.assertTrue(response.context['form'].errors)
        duplicate=mutate_template(self.user,'duplicate',template_id=self.master.pk,revision=self.master.revision,name='Second master',reason='Test')
        response=self.client.get(url);self.assertEqual(response.context['form'].fields['source'].widget.input_type,'select')
        self.assertEqual(self.client.post(url,{'month':'2026-11','run_date':'2026-11-24'}).status_code,200)
        response=self.client.post(url,{'month':'2026-11','run_date':'2026-11-24','source':latest_version(duplicate).pk})
        self.assertEqual(response.status_code,302);self.assertEqual(WorkbookQARecord.objects.filter(book=book).count(),2)
        annual=reverse('qa_book_new_qa',args=[book.pk,'annual']);self.assertTrue(self.client.get(annual).context['no_sources'])
        golden=mutate_template(self.admin,'add',name='Annual',frequency='annual',data=workbook_bytes(),filename='Annual.xlsx',reason='Test')
        master=mutate_template(self.user,'inherit',template_id=golden.pk,revision=1,machine_id=self.machine.pk,name='Annual master',reason='Test')
        response=self.client.post(annual,{'year':2026,'run_date':'2026-08-10'})
        self.assertEqual(response.status_code,302);self.assertTrue(WorkbookQARecord.objects.filter(book=book,frequency='annual',working_path__contains='/Annual_2026_08_10/').exists())
        self.client.force_login(self.outside);self.assertEqual(self.client.get(url).status_code,403)
        self.client.force_login(self.admin);self.assertEqual(self.client.get(url).status_code,403)
    def legacy_run(self):
        run=self.start();new=private_path(run.working_path);old=new.parent.parent.parent/new.parent.name
        new.parent.rename(old);run.working_path=(PurePosixPath(run.working_path).parent.parent.parent/new.parent.name/'QA.xlsx').as_posix();run.book=None;run.save(update_fields=['working_path','book']);return run
    def test_folder_upgrade_preserves_bytes_mtime_extra_files_and_frozen_sources(self):
        run=self.legacy_run();old=private_path(run.working_path);data=old.read_bytes();mtime=old.stat().st_mtime_ns
        (old.parent/'notes.txt').write_text('Preserve me')
        frozen=private_path('_History/test_frozen.xlsx');frozen.parent.mkdir(parents=True,exist_ok=True);frozen.write_bytes(data)
        source=SavedReportSource.objects.create(record=run,relative_path='_History/test_frozen.xlsx',sha256=sha256(data).hexdigest(),size=len(data),catalog={},payload={'old_path':run.working_path},created_by=self.user)
        original_payload=source.payload.copy()
        with TemporaryDirectory() as rollback:self.assertEqual(reorganize_books(rollback_root=rollback),1);self.assertTrue(list(Path(rollback).rglob('manifest.json')))
        run.refresh_from_db();moved=private_path(run.working_path)
        self.assertIn('/2026/Monthly_',run.working_path);self.assertEqual(moved.read_bytes(),data);self.assertEqual(moved.stat().st_mtime_ns,mtime)
        self.assertEqual((moved.parent/'notes.txt').read_text(),'Preserve me');self.assertFalse(old.exists())
        source.refresh_from_db();self.assertEqual(source.payload,original_payload);self.assertEqual(frozen.read_bytes(),data)
    def test_folder_upgrade_collision_and_audit_failure_restore_old_path(self):
        run=self.legacy_run();old=private_path(run.working_path);data=old.read_bytes()
        target=private_path(str(PurePosixPath(run.working_path).parent.parent)+'/2026/'+old.parent.name)
        target.mkdir(parents=True)
        with TemporaryDirectory() as rollback:
            with self.assertRaises(ValidationError):reorganize_books(rollback_root=rollback)
        target.rmdir();run.refresh_from_db();self.assertTrue(old.is_file());self.assertIsNone(run.book_id)
        with TemporaryDirectory() as rollback,patch('qa.models.AuditEvent.objects.create',side_effect=RuntimeError('audit failure')):
            with self.assertRaises(RuntimeError):reorganize_books(rollback_root=rollback)
        run.refresh_from_db();self.assertIsNone(run.book_id);self.assertEqual(old.read_bytes(),data);self.assertFalse(target.exists())
        with TemporaryDirectory() as rollback,patch('qa.book_storage.assert_closed',side_effect=ValidationError('busy')):
            with self.assertRaises(ValidationError):reorganize_books(rollback_root=rollback)
        self.assertEqual(old.read_bytes(),data)
