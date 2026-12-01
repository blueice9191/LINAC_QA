import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from django.test import TestCase,Client
from django.urls import reverse
from django.core.exceptions import PermissionDenied,ValidationError
from .test_workbook_qa import LocalWorkbookTests
from .models import DicomAnalysis,AuditEvent
from . import dicom_services as s
from .dicom_engine import classify
from .dicom_options import DEFAULTS,PLANAR_CLASSES
from .book_lifecycle import rename_book,delete_book,deletion_preview
from .deletion_services import delete_qa,deletion_token,affected_reports

class DicomAnalysisTests(TestCase):
    setUp=LocalWorkbookTests.setUp
    start_qa=LocalWorkbookTests.start
    def data(self,run,**changes):
        run.machine.refresh_from_db()
        return dict(DEFAULTS,mlc='millennium120',folder=self.storage,folder_token=s.folder_token(self.user,run,self.storage),revision=run.machine.revision)|changes
    def start_job(self,run,**changes):
        with patch('qa.dicom_services.check_local_open'),patch('qa.dicom_services.launch') as launch,self.captureOnCommitCallbacks(execute=True):
            job=s.start(self.user,run,self.data(run,**changes),'127.0.0.1')
        launch.assert_called_once();return job
    def complete(self,job):
        folder,pdf=s.paths(job);pdf.write_bytes(b'%PDF-1.4 test fixture')
        (folder/'results.json').write_text('{}')
        (folder/'status.json').write_text(json.dumps({'state':'complete','summary':{'computed':2,'pdf_sha256':sha256(pdf.read_bytes()).hexdigest()}}))
        return s.refresh(job)
    def test_defaults_from_identity_then_shared_overrides_stale_and_audit(self):
        self.machine.mlc_type='hd120';self.machine.save()
        run=self.start_qa();self.assertEqual(s.defaults(self.machine)['mlc'],'hd120')
        job=self.start_job(run,mlc='millennium120',mv='lasvegas',cbct='504');self.complete(job)
        self.machine.refresh_from_db();self.assertEqual(s.defaults(self.machine)['mv'],'lasvegas')
        self.assertEqual(self.machine.mlc_type,'hd120')
        self.assertTrue(AuditEvent.objects.filter(action='linac.dicom_defaults').exists())
        other=self.start_qa();other.editor=self.peer;other.save()
        self.client.force_login(self.peer)
        form=self.client.get(reverse('dicom_analysis',args=[other.pk])).context['form']
        self.assertEqual(form.initial['mv'],'lasvegas');self.assertEqual(form.initial['mlc'],'millennium120')
        with patch('qa.dicom_services.check_local_open'),self.assertRaises(ValidationError):s.start(self.user,run,self.data(run,revision=1),'127.0.0.1')
    def test_scope_tokens_csrf_and_invalid_choices(self):
        run=self.start_qa();url=reverse('dicom_analysis',args=[run.pk])
        for actor in [self.peer,self.outside]:
            self.client.force_login(actor);self.assertEqual(self.client.get(url).status_code,403)
        with self.assertRaises(ValidationError):s.selected_folder(self.peer,run,s.folder_token(self.user,run,self.storage))
        with self.assertRaises(ValidationError):s.selected_folder(self.user,run,'tampered')
        protected=Client(enforce_csrf_checks=True);protected.force_login(self.user);self.assertEqual(protected.post(url,self.data(run)).status_code,403)
        self.assertFalse(s.AnalysisForm(self.data(run,mv='import os')).is_valid())
        self.client.force_login(self.user)
        self.site.members.remove(self.user);self.assertEqual(self.client.get(url).status_code,403)
    def test_running_lifecycle_and_duplicate_job_guards(self):
        run=self.start_qa();job=self.start_job(run)
        with patch('qa.dicom_services.check_local_open'),self.assertRaises(ValidationError):s.start(self.user,run,self.data(run),'127.0.0.1')
        with self.assertRaises(ValidationError):rename_book(self.user,run.book_id,label='New',revision=1)
        with self.assertRaises(ValidationError):delete_qa(self.user,run.pk,confirmed=True,token=deletion_token(run,affected_reports(run)))
        with self.assertRaises(ValidationError):delete_book(self.user,run.book_id,confirmed=True,token=deletion_preview(run.book)['token'])
        self.assertEqual(DicomAnalysis.objects.count(),1)
        self.complete(job);rename_book(self.user,run.book_id,label='Renamed',revision=1)
        job.refresh_from_db();job.record.refresh_from_db();self.assertTrue(s.paths(job)[1].is_file())
    def test_completion_integrity_open_access_and_cascade_cleanup(self):
        run=self.start_qa();job=self.complete(self.start_job(run));folder,pdf=s.paths(job)
        with patch('qa.dicom_services.check_local_open'),patch('qa.dicom_services.os.startfile',create=True) as opened:
            s.report_file(self.user,job,'127.0.0.1');opened.assert_called_once_with(str(pdf))
        with self.assertRaises(PermissionDenied):s.report_file(self.peer,job)
        with self.assertRaises(ValidationError):s.report_file(self.user,job,'192.0.2.2')
        response=self.client.get(reverse('dicom_pdf_download',args=[job.pk]));self.assertEqual(response.status_code,200)
        b''.join(response.streaming_content)
        pdf.write_bytes(b'tampered')
        with self.assertRaises(ValidationError):s.report_file(self.user,job)
        with self.captureOnCommitCallbacks(execute=True):delete_qa(self.user,run.pk,confirmed=True,token=deletion_token(run,affected_reports(run)))
        self.assertFalse(folder.exists());self.assertFalse(pdf.exists());self.assertFalse(DicomAnalysis.objects.exists())
    def test_launch_and_source_failures_preserve_settings_and_evidence(self):
        run=self.start_qa()
        with patch('qa.dicom_services.check_local_open'),patch('qa.dicom_services.launch',side_effect=OSError()),self.captureOnCommitCallbacks(execute=True):job=s.start(self.user,run,self.data(run),'127.0.0.1')
        job.refresh_from_db();self.assertEqual(job.state,'failed');self.assertTrue(s.paths(job)[0].is_dir())
        self.assertTrue(AuditEvent.objects.filter(action='dicom.analysis_failed').exists())
        before=self.machine.dicom_defaults
        with patch('qa.dicom_services.check_local_open'),patch('qa.dicom_services.audit',side_effect=RuntimeError()),self.assertRaises(RuntimeError):s.start(self.user,run,self.data(run),'127.0.0.1')
        self.assertEqual(DicomAnalysis.objects.count(),1)
    def test_classifier_rules_and_explicit_unknown(self):
        labels={'MLC-1-2-1_G0':'pf','T1.1_PF_RA':'pf','VMAT-1-3-1_DRGS':'drgs','VMAT-1-4-2_ST':'drmlc','FS-6-6-20-20-0-7':'field','10x10MLC':'light','15X15Jaw':'light','KV-1-1-65kV_SI':'kv','MV-2-2-2.5_SI':'mv','Unknown image':'unclassified'}
        for label,expected in labels.items():self.assertEqual(classify({'RTImageLabel':label}),expected)
        self.assertEqual(len(PLANAR_CLASSES),10)
    def test_new_analysis_invalidates_delete_confirmation_and_purge_rollback(self):
        run=self.start_qa();token=deletion_token(run,[])
        job=self.complete(self.start_job(run));folder,pdf=s.paths(job)
        with self.assertRaises(ValidationError):delete_qa(self.user,run.pk,confirmed=True,token=token)
        with patch('qa.deletion_services.audit',side_effect=RuntimeError()),self.assertRaises(RuntimeError):
            delete_qa(self.user,run.pk,confirmed=True,token=deletion_token(run,[]))
        self.assertTrue(folder.is_dir());self.assertTrue(pdf.is_file());self.assertTrue(DicomAnalysis.objects.filter(pk=job.pk).exists())

    def test_elekta_choices_defaults_and_shared_job_configuration(self):
        from .directory_forms import LinacTextForm
        choices=[key for key,label in LinacTextForm().fields['mlc_type'].choices if key]
        self.assertEqual(choices,['millennium120','hd120','agility160','synergy80','dual_stack','other'])
        for key in ['agility160','synergy80']:
            self.machine.mlc_type=key;self.machine.dicom_defaults={};self.machine.save()
            self.assertEqual(s.defaults(self.machine)['mlc'],key)
            run=self.start_qa();job=self.start_job(run,mlc=key);self.complete(job)
            self.machine.refresh_from_db();self.assertEqual(s.defaults(self.machine)['mlc'],key)
            self.assertEqual(job.configuration['mlc'],key)
            form=LinacTextForm({'name':'Test','serial':'123','mlc_type':key,'dicom_location':''})
            self.assertTrue(form.is_valid(),form.errors)
