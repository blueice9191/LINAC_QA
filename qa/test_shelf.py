from datetime import date
from unittest.mock import patch
from django.test import TestCase,Client
from django.urls import reverse
from django.core.exceptions import PermissionDenied,ValidationError
from .test_workbook_qa import LocalWorkbookTests
from .models import AuditEvent
from .workbook_qa_services import open_workbook_folder
from .workbook_services import private_path,mutate_template,latest_version
from .test_workbook_templates import workbook_bytes

class YearShelfTests(TestCase):
    setUp=LocalWorkbookTests.setUp
    start=LocalWorkbookTests.start
    def test_year_groups_use_period_repeats_and_year_paging(self):
        for i in range(13):self.start(label=f'Repeat {i}')
        self.start(run_date=date(2025,12,8),label='Prior year')
        golden=mutate_template(self.admin,'add',name='Annual',frequency='annual',data=workbook_bytes(),filename='Annual.xlsx',reason='Test')
        master=mutate_template(self.user,'inherit',template_id=golden.pk,revision=1,machine_id=self.machine.pk,name='Annual master',reason='Test')
        self.start(source_id=latest_version(master).pk,run_date=date(2026,5,10),label='Annual run')
        base=reverse('dashboard')+f'?linac={self.machine.pk}'
        response=self.client.get(base);self.assertEqual({b.label:b.total for b in response.context['books']},{'2026':14,'2025':1})
        self.assertNotContains(response,'class="qa-page-card"')
        response=self.client.get(base+'&year=2026');self.assertEqual(len(response.context['runs']),12);self.assertTrue(response.context['has_more'])
        self.assertContains(response,'Annual');self.assertContains(response,'Open Spreadsheet');self.assertContains(response,'Open Folder')
        self.assertNotContains(response,'Prior year')
        response=self.client.get(base+'&year=2026&take=24');self.assertEqual(len(response.context['runs']),14);self.assertFalse(response.context['has_more'])
        response=self.client.get(base+'&year=2025');self.assertEqual(len(response.context['runs']),1);self.assertContains(response,'Prior year')
        self.assertEqual(self.client.get(base+'&year=bad').status_code,404)
        self.assertEqual(self.client.get(reverse('dashboard')+'?year=2026').context['selected_machine'],self.machine.pk)
        self.client.force_login(self.outside);self.assertEqual(self.client.get(base).status_code,403)
    def test_open_folder_uses_retained_parent_and_rejects_unauthorized_remote_missing(self):
        run=self.start();url=reverse('workbook_qa_folder',args=[run.pk])
        self.assertEqual(self.client.get(url).status_code,405)
        protected=Client(enforce_csrf_checks=True);protected.force_login(self.user);self.assertEqual(protected.post(url).status_code,403)
        with self.settings(LOCAL_EXCEL_OPEN=True),patch('qa.workbook_qa_services.os.name','nt'),patch('qa.workbook_qa_services.os.startfile',create=True) as launch:
            self.assertEqual(self.client.post(url,{'path':'C:/forged'}).status_code,302)
            launch.assert_called_once_with(str(private_path(run.working_path).parent))
            for actor in [self.peer,self.outside]:
                with self.assertRaises(PermissionDenied):open_workbook_folder(actor,run,'127.0.0.1')
            with self.assertRaises(ValidationError):open_workbook_folder(self.user,run,'192.0.2.1')
            open_workbook_folder(self.admin,run,'127.0.0.1')
        self.assertTrue(AuditEvent.objects.filter(action='workbook_qa.folder_opened').exists())
        private_path(run.working_path).unlink()
        with self.assertRaises(ValidationError):open_workbook_folder(self.user,run,'127.0.0.1')
        run.working_path=None
        with self.assertRaises(ValidationError):open_workbook_folder(self.admin,run,'127.0.0.1')
