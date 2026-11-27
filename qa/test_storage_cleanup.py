from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
import os
from django.core.exceptions import ValidationError,PermissionDenied
from django.db import DatabaseError,transaction
from django.test import TestCase,Client
from django.urls import reverse
from django.utils import timezone
from .test_workbook_qa import LocalWorkbookTests
from .models import ArchivedStorageFile,WorkbookTemplate,AuditEvent
from .workbook_services import private_path,read_version,latest_version,mutate_template,storage_root
from .storage_cleanup import preview,cleanup,archive_root,archive_files


class StorageCleanupTests(TestCase):
    def setUp(self):LocalWorkbookTests.setUp(self)

    def test_golden_delete_keeps_inherited_evidence_and_rejects_mutation(self):
        old=latest_version(self.golden);original=private_path(old.relative_path);data=read_version(old)
        with self.captureOnCommitCallbacks(execute=True):mutate_template(self.admin,'delete',template_id=self.golden.pk,revision=self.golden.revision,confirmed=True,reason='Test confirmed deletion')
        self.assertFalse(original.exists());self.assertEqual(read_version(old),data)
        self.assertTrue(private_path(old.relative_path).is_relative_to(archive_root()))
        self.assertEqual(read_version(self.master.source_version),data)
        with self.assertRaises(DatabaseError),transaction.atomic():ArchivedStorageFile.objects.update(sha256='0'*64)

    def test_superseded_golden_archive_does_not_hide_current(self):
        first=latest_version(self.golden);oldpath=private_path(first.relative_path)
        with self.captureOnCommitCallbacks(execute=True):
            mutate_template(self.admin,'edit',template_id=self.golden.pk,revision=self.golden.revision,name='New golden',data=read_version(first),filename='Changed.xlsx',reason='Revision')
        self.golden.refresh_from_db();current=latest_version(self.golden)
        self.assertFalse(oldpath.exists());self.assertTrue(private_path(current.relative_path).is_relative_to(storage_root()/'GoldenTemplates'))
        self.assertTrue(private_path(first.relative_path).is_relative_to(archive_root()))

    def test_preview_cleanup_preserves_history_and_unknown_files(self):
        first=latest_version(self.golden);raw=storage_root()/first.relative_path
        # Model a pre-existing soft-deleted golden template, before automatic archival.
        self.golden.is_deleted=True;self.golden.save(update_fields=['is_deleted'])
        temp=storage_root()/'GoldenTemplates'/'Interrupted_T999_v0001.writing';temp.write_bytes(b'incomplete')
        old=(timezone.now()-timedelta(days=2)).timestamp();os.utime(temp,(old,old))
        unknown=storage_root()/'do-not-delete.txt';unknown.write_text('unmanaged user content')
        active=private_path(latest_version(self.master).relative_path)
        plan=preview(self.admin);self.assertEqual(len(plan['archive']),1);self.assertEqual(len(plan['temporary']),1)
        with self.captureOnCommitCallbacks(execute=True):result=cleanup(self.admin,token=plan['token'],confirmed=True)
        self.assertFalse(raw.exists());self.assertFalse(temp.exists());self.assertTrue(unknown.exists());self.assertTrue(active.exists())
        self.assertEqual(read_version(first),private_path(first.relative_path).read_bytes())
        self.assertTrue(AuditEvent.objects.filter(action='storage.cleaned').exists())

    def test_stale_preview_permissions_csrf_and_lock_guard(self):
        url=reverse('storage_cleanup');self.assertEqual(self.client.get(url).status_code,403)
        self.client.force_login(self.admin);self.assertContains(self.client.get(url),'Clean Up Temporary Files')
        secure=Client(enforce_csrf_checks=True);secure.force_login(self.admin);self.assertEqual(secure.post(url,{}).status_code,403)
        with self.assertRaises(PermissionDenied):preview(self.user)
        plan=preview(self.admin);(storage_root()/'new.txt').write_text('changed inventory')
        with self.assertRaises(ValidationError):cleanup(self.admin,token=plan['token'],confirmed=True)
        with patch('qa.storage_cleanup.assert_closed',side_effect=ValidationError('open')):
            self.golden.is_deleted=True;self.golden.save(update_fields=['is_deleted'])
            with self.assertRaises(ValidationError):preview(self.admin)

    def test_audit_failure_rolls_back_copies_and_mapping(self):
        self.golden.is_deleted=True;self.golden.save(update_fields=['is_deleted']);version=latest_version(self.golden)
        source=private_path(version.relative_path);plan=preview(self.admin)
        with patch('qa.storage_cleanup.audit',side_effect=RuntimeError('audit failed')):
            with self.assertRaises(RuntimeError):cleanup(self.admin,token=plan['token'],confirmed=True)
        self.assertTrue(source.exists());self.assertFalse(ArchivedStorageFile.objects.exists());self.assertFalse((archive_root()/version.relative_path).exists())

    def test_new_history_is_outside_operational_workspace_and_paths_are_safe(self):
        path=private_path('_History/Test/new.xlsx');self.assertTrue(path.is_relative_to(archive_root()))
        for value in ['../escape.xlsx','/absolute.xlsx','folder/../escape.xlsx','folder\\escape.xlsx']:
            with self.assertRaises(ValidationError):private_path(value)

    def test_retired_workspace_with_qa_and_extra_files_keeps_folder_resolution(self):
        from datetime import date
        from .workbook_qa_services import start_workbook
        from .deletion_services import delete_qa,deletion_token,affected_reports
        record=start_workbook(self.user,machine_id=self.machine.pk,source_id=latest_version(self.master).pk,run_date=date(2025,11,3),label='Historical trial')
        original=private_path(record.working_path);data=original.read_bytes()
        extra=original.parent/'retained-note.txt';extra.write_text('Keep this extra file')
        self.site.name='Template verification site';self.site.is_deleted=True;self.site.save(update_fields=['name','is_deleted'])
        self.machine.is_deleted=True;self.machine.save()
        plan=preview(self.admin)
        with self.captureOnCommitCallbacks(execute=True):cleanup(self.admin,token=plan['token'],confirmed=True)
        self.assertFalse(original.exists());self.assertEqual(private_path(record.working_path).read_bytes(),data)
        self.assertTrue(private_path(record.book.relative_folder).is_relative_to(archive_root()))
        self.assertEqual((private_path(record.working_path).parent/'retained-note.txt').read_text(),'Keep this extra file')
        with self.captureOnCommitCallbacks(execute=True):delete_qa(self.admin,record.pk,confirmed=True,token=deletion_token(record,affected_reports(record)))
        self.assertFalse(private_path(record.working_path).exists())
