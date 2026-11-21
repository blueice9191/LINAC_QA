from copy import deepcopy
from datetime import date
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import DatabaseError,transaction
from django.test import TestCase
from django.urls import reverse
from .models import Site,Machine,TrendReportSnapshot,SavedReportSource
from .test_workbook_extraction import sample_catalog,named_workbook
from .workbook_services import mutate_template,latest_version,private_path,read_version
from .workbook_qa_services import start_workbook
from .workbook_report_services import create_report,present_report


class SavedWorkbookReportTests(TestCase):
    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory());self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('admin');self.user=U.objects.create_user('editor');self.peer=U.objects.create_user('peer');self.outside=U.objects.create_user('outside')
        self.site=Site.objects.create(name='Site');self.site.members.add(self.user,self.peer)
        self.machine=Machine.objects.create(site=self.site,name='Linac',serial='123');self.machine.users.add(self.user,self.peer)
        golden=mutate_template(self.admin,'add',name='Golden',frequency='monthly',data=named_workbook(),filename='Master.xlsx',reason='Test')
        self.master=mutate_template(self.user,'inherit',template_id=golden.pk,revision=1,machine_id=self.machine.pk,name='Master',reason='Test')
        self.catalog=sample_catalog();g=self.catalog['groups'][0]
        g.update(group_id='monthly.D1',display_label='D1 Flatness',status='Test fixture',report_context={'measurement_date':{'excel_name':'QA_Monthly_META_0001'}})
        for f in g['members']:f.update(label=f['excel_name'],dimensions={'energy_id':'6MeV'},unit='%' if f['role']=='numeric measurement' else None)
        self.enterContext(patch('qa.workbook_extraction.catalog_for_workbook',side_effect=lambda data:deepcopy(self.catalog)))
    def run_copy(self,month=11,day=3,user=None,saved=True,data=None):
        record=start_workbook(user or self.user,machine_id=self.machine.pk,source_id=latest_version(self.master).pk,run_date=date(2026,month,day),label=f'Trial {month}/{day}')
        if saved:
            path=private_path(record.working_path);path.write_bytes(data or named_workbook())
            os.utime(path,ns=(record.initial_mtime_ns+1000000,record.initial_mtime_ns+1000000))
        return record
    def report(self,**kwargs):
        values={'machine_id':self.machine.pk,'from_month':date(2026,3,1),'to_month':date(2026,11,1),'sections':[]};values.update(kwargs)
        return create_report(self.user,**values)
    def test_months_repeats_performers_and_untouched_copies(self):
        first=self.run_copy(month=3);second=self.run_copy(day=3,user=self.peer);third=self.run_copy(day=3);untouched=self.run_copy(saved=False);outside=self.run_copy(month=12)
        report=self.report();self.assertEqual([r['id'] for r in report.payload['runs']],[first.pk,second.pk,third.pk])
        self.assertTrue(any('untouched' in x for x in report.payload['warnings']))
        self.assertEqual(SavedReportSource.objects.count(),3)
        ticks=present_report(report.payload)[0]['charts'][0]['xticks'];self.assertEqual(ticks[0]['label'],'2026-03');self.assertEqual(ticks[-1]['label'],'2026-11')
    def test_report_and_exact_sources_immutable_after_excel_resave(self):
        run=self.run_copy();report=self.report();old=deepcopy(report.payload);source=SavedReportSource.objects.get()
        data=read_version(source);private_path(run.working_path).write_bytes(named_workbook(value='<c r="A1"><v>0.75</v></c>'))
        newer=self.report();report.refresh_from_db();self.assertEqual(report.payload,old);self.assertEqual(read_version(source),data)
        self.assertEqual(newer.payload['groups'][0]['series'][0]['points'][str(run.pk)]['value'],0.75)
        for Model,pk in [(TrendReportSnapshot,report.pk),(SavedReportSource,source.pk)]:
            with self.assertRaises(DatabaseError),transaction.atomic():Model.objects.filter(pk=pk).delete()
    def test_units_errors_gaps_and_empty_report(self):
        self.assertEqual(self.report().payload['runs'],[])
        first=self.run_copy();self.catalog['groups'][0]['members'][0]['unit']='mm'
        second=self.run_copy(day=25,data=named_workbook(value='<c r="A1" t="e"><v>#DIV/0!</v></c>'))
        report=self.report();self.assertTrue(any(i['state']=='excel_error' for i in report.payload['issues']))
        points=report.payload['groups'][0]['series'][0]['points'];self.assertIsNone(points[str(second.pk)]['value'])
        self.assertEqual(points[str(first.pk)]['value'],0.5)
    def test_permissions_printable_ui_source_and_atomic_failure(self):
        run=self.run_copy();report=self.report();self.client.force_login(self.peer)
        self.assertContains(self.client.get(reverse('workbook_trend_report',args=[report.pk])),'Print report')
        source=SavedReportSource.objects.get();download=reverse('report_source_download',args=[source.pk])
        self.assertEqual(b''.join(self.client.get(download).streaming_content),read_version(source))
        self.client.force_login(self.outside);self.assertEqual(self.client.get(download).status_code,403)
        with self.assertRaises(PermissionDenied):create_report(self.admin,machine_id=self.machine.pk,from_month=date(2026,1,1),to_month=date(2026,12,1),sections=[])
        with self.assertRaises(ValidationError):self.report(from_month=date(2027,1,1))
        files=set(private_path('_History').rglob('*.xlsx'))
        with patch('qa.workbook_report_services.audit',side_effect=RuntimeError('audit')):
            with self.assertRaises(RuntimeError):self.report()
        self.assertEqual(set(private_path('_History').rglob('*.xlsx')),files);self.assertEqual(SavedReportSource.objects.count(),1)
        self.client.force_login(self.user);private_path(source.relative_path).write_bytes(b'tampered')
        self.assertEqual(self.client.get(download).status_code,409)
