from unittest.mock import patch
from django.test import TestCase,Client
from django.urls import reverse
from django.core.exceptions import PermissionDenied,ValidationError
from .test_workbook_qa import LocalWorkbookTests
from .models import UserPreference,AuditEvent
from .directory_services import mutate_directory

class DicomPreparationTests(TestCase):
    setUp=LocalWorkbookTests.setUp
    start=LocalWorkbookTests.start
    def test_background_default_persistence_isolation_and_csrf(self):
        self.assertContains(self.client.get(reverse('accounts')),'precision-background')
        self.assertEqual(self.client.post(reverse('user_motion'),{'background_motion':'off'}).status_code,302)
        self.assertFalse(UserPreference.objects.get(user=self.user).background_motion)
        self.assertNotContains(self.client.get(reverse('accounts')),'class="precision-background"')
        self.client.force_login(self.peer)
        self.assertContains(self.client.get(reverse('accounts')),'class="precision-background"')
        self.assertEqual(self.client.post(reverse('user_motion'),{'background_motion':'bad'}).status_code,400)
        protected=Client(enforce_csrf_checks=True);protected.force_login(self.user)
        self.assertEqual(protected.post(reverse('dicom_pick'),{'machine':self.machine.pk}).status_code,403)
    def test_identity_guard_dicom_audit_and_stale_revision(self):
        url=reverse('accounts')+f'?site={self.site.pk}&linac={self.machine.pk}&action=linac_edit'
        response=self.client.get(url);self.assertTrue(response.context['form'].fields['name'].disabled)
        self.assertEqual(self.client.post(url,{'name':'forged','serial':'forged','dicom_location':'D:/Images','revision':1}).status_code,302)
        self.machine.refresh_from_db();self.assertEqual(self.machine.name,'My linac');self.assertEqual(self.machine.serial,'123');self.assertEqual(self.machine.dicom_location,'D:/Images')
        event=AuditEvent.objects.filter(action='linac.edited').latest('pk');self.assertIn('D:/Images',str(event.after))
        with self.assertRaises(ValidationError):mutate_directory(self.user,'linac_edit',{'revision':1,'dicom_location':'other'},self.site.pk,self.machine.pk)
        self.site.members.remove(self.user)
        self.assertEqual(self.client.get(url).status_code,403)
    def test_analysis_scope_and_picker_start_cancel_fallback(self):
        run=self.start();url=reverse('dicom_analysis',args=[run.pk]);pick=reverse('dicom_pick')
        self.assertContains(self.client.get(url),'not implemented yet')
        self.machine.dicom_location=self.storage;self.machine.save()
        with patch('qa.dicom_ui.os.name','nt'),patch('qa.dicom_ui.choose_directory',return_value='') as chooser:
            self.assertEqual(self.client.post(pick,{'run':run.pk}).json(),{'path':''})
            self.assertEqual(str(chooser.call_args.args[0]),self.storage)
        self.machine.dicom_location='Z:/nonexistent_qa_fixture';self.machine.save()
        with patch('qa.dicom_ui.os.name','nt'),patch('qa.dicom_ui.choose_directory',return_value=self.storage) as chooser:
            self.assertEqual(self.client.post(pick,{'run':run.pk}).status_code,200)
            self.assertEqual(str(chooser.call_args.args[0]),self.storage)
        self.client.force_login(self.peer);self.assertEqual(self.client.get(url).status_code,403)
        self.client.force_login(self.outside);self.assertEqual(self.client.get(url).status_code,403)
        self.client.force_login(self.admin);self.assertEqual(self.client.get(url).status_code,200)
        self.assertEqual(self.client.post(pick,{'run':run.pk},REMOTE_ADDR='192.0.2.2').status_code,400)

    def test_mlc_choices_persist_audit_and_regular_identity_guard(self):
        url=reverse('accounts')+f'?site={self.site.pk}&linac={self.machine.pk}&action=linac_edit'
        self.assertEqual(self.machine.mlc_type,'')
        self.client.force_login(self.admin)
        for value in ['millennium120','hd120','dual_stack','other']:
            self.machine.refresh_from_db()
            response=self.client.post(url,{'name':self.machine.name,'serial':self.machine.serial,'revision':self.machine.revision,'mlc_type':value})
            self.assertEqual(response.status_code,302)
            self.machine.refresh_from_db();self.assertEqual(self.machine.mlc_type,value)
            self.assertEqual(AuditEvent.objects.filter(action='linac.edited').latest('pk').after['mlc_type'],value)
        response=self.client.post(url,{'name':'Changed','serial':'x','revision':self.machine.revision,'mlc_type':'unrecognized'})
        self.assertEqual(response.status_code,200);self.assertTrue(response.context['form'].errors)
        self.client.force_login(self.user)
        self.assertTrue(self.client.get(url).context['form'].fields['mlc_type'].disabled)
        response=self.client.post(url,{'name':'forged','serial':'forged','revision':self.machine.revision,'mlc_type':'hd120','dicom_location':'D:/Images'})
        self.assertEqual(response.status_code,302);self.machine.refresh_from_db();self.assertEqual(self.machine.mlc_type,'other')

        created=mutate_directory(self.admin,'linac_add',{'name':'New MLC linac','serial':'MLC123','mlc_type':'hd120'},site_id=self.site.pk)
        from .models import Machine
        self.assertEqual(Machine.objects.get(pk=created['linac']).mlc_type,'hd120')
