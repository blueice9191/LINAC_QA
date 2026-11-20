from copy import deepcopy
from datetime import date
from unittest.mock import patch
from django.core.exceptions import PermissionDenied
from django.db import DatabaseError,transaction
from django.test import TestCase
from django.urls import reverse
from .models import TrendReportSnapshot
from . import test_workbook_trends as fixtures
from .test_workbook_extraction import sample_catalog,named_workbook
from .workbook_report_services import create_report,present_report
from .workbook_qa_services import upload_workbook
from .workbook_import_services import import_revision


class RetainedTrendReportTests(TestCase):
    make_run=fixtures.CompletedMonthlyDatasetTests.make_run
    returned=fixtures.CompletedMonthlyDatasetTests.returned
    complete=fixtures.CompletedMonthlyDatasetTests.complete

    def setUp(self):
        fixtures.CompletedMonthlyDatasetTests.setUp(self)
        self.catalog=sample_catalog();group=self.catalog['groups'][0]
        group.update(group_id='monthly.D1.electron_flatness_symmetry',display_label='D1 · Electron flatness and symmetry',status='Test fixture',report_context={'measurement_date':{'excel_name':'QA_Monthly_META_0001'}})
        for field in group['members']:field.update(label=field['excel_name'],dimensions={'energy_id':'electron.6mev'},unit='%' if field['role']=='numeric measurement' else None)
        group['report_context']['machine_identity']={'source':'platform QA record linac'}
        self.enterContext(patch('qa.workbook_import_services.current_catalog',return_value=self.catalog))
        self.enterContext(patch('qa.workbook_report_views.current_catalog',return_value=self.catalog))

    def report(self,**kwargs):
        values={'machine_id':self.machine.pk,'from_month':date(2026,3,1),'to_month':date(2026,11,1),'sections':[]};values.update(kwargs)
        return create_report(self.user,**values)

    def test_report_keeps_repeat_points_and_exact_sources_after_new_completion(self):
        first=self.make_run();second=self.make_run(day=25,user=self.peer)
        for run in [first,second]:self.complete(run,self.returned(run))
        saved=self.report();original=deepcopy(saved.payload)
        self.assertEqual(len(saved.payload['runs']),2)
        self.assertEqual(len(saved.payload['groups'][0]['series'][0]['points']),2)
        self.assertFalse(any(i['item'].endswith('machine_identity') for i in saved.payload['issues']))
        ticks=present_report(saved.payload)[0]['charts'][0]['xticks']
        self.assertEqual(ticks[0]['label'],'2026-03');self.assertEqual(ticks[-1]['label'],'2026-11')
        first.refresh_from_db()
        upload_workbook(self.admin,record_id=first.pk,revision=first.revision,data=named_workbook(value='<c r="A1"><v>0.75</v></c>'),filename='New.xlsx',reason='Synthetic correction',excel_saved=True)
        imported=import_revision(self.admin,record_id=first.pk,version_id=first.file_versions.latest('number').pk);self.complete(first,imported)
        newer=self.report();saved.refresh_from_db();self.assertEqual(saved.payload,original)
        self.assertNotEqual(saved.payload['runs'][0]['file_revision'],newer.payload['runs'][0]['file_revision'])
        self.assertEqual(newer.payload['groups'][0]['series'][0]['points'][str(first.pk)]['value'],0.75)
        with self.assertRaises(DatabaseError),transaction.atomic():TrendReportSnapshot.objects.filter(pk=saved.pk).update(payload={})

    def test_incompatible_units_are_separate_and_errors_stay_gaps_not_zero(self):
        first=self.make_run();self.complete(first,self.returned(first))
        self.catalog['groups'][0]['members'][0]['unit']='mm'
        second=self.make_run(day=25);second.refresh_from_db()
        upload_workbook(self.admin,record_id=second.pk,revision=second.revision,data=named_workbook(value='<c r="A1" t="e"><v>#DIV/0!</v></c>'),filename='Error.xlsx',reason='Synthetic error case',excel_saved=True)
        imported=import_revision(self.admin,record_id=second.pk,version_id=second.file_versions.latest('number').pk);self.complete(second,imported)
        saved=self.report();numeric=[s for s in saved.payload['groups'][0]['series'] if s['role']=='numeric measurement']
        self.assertEqual({s['unit'] for s in numeric},{'%','mm'})
        self.assertTrue(any(i['state']=='excel_error' for i in saved.payload['issues']))
        view=present_report(saved.payload)
        self.assertEqual(sum(len(line['dots']) for chart in view[0]['charts'] for line in chart['lines']),1)
        self.assertNotIn(0,[p['value'] for s in numeric for p in s['points'].values() if p['value'] is not None])

    def test_form_ranges_sections_permissions_and_printable_result(self):
        run=self.make_run();self.complete(run,self.returned(run))
        self.client.force_login(self.peer)
        choose=reverse('workbook_trend_choose',args=[self.machine.pk])
        self.assertEqual(self.client.get(choose).status_code,200)
        self.assertContains(self.client.post(choose,{'from_month':'2026-12','to_month':'2026-03'}),'on or after')
        response=self.client.post(choose,{'from_month':'2026-03','to_month':'2026-11','sections':['monthly.D1.electron_flatness_symmetry']})
        self.assertEqual(response.status_code,302)
        saved=TrendReportSnapshot.objects.get();url=reverse('workbook_trend_report',args=[saved.pk]);response=self.client.get(url)
        self.assertContains(response,'Print report');self.assertContains(response,'<svg',html=False)
        self.assertContains(response,'Retained source revisions');self.assertContains(response,'50.00%')
        self.assertContains(response,'1900-01-01')
        self.client.force_login(self.outside)
        self.assertEqual(self.client.get(url).status_code,403)
        self.assertEqual(self.client.post(choose,{'from_month':'2026-03','to_month':'2026-11'}).status_code,403)
        self.assertEqual(TrendReportSnapshot.objects.count(),1)

    def test_empty_and_section_filtered_reports_are_explicit(self):
        empty=self.report();self.assertEqual(empty.payload['runs'],[])
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse('workbook_trend_report',args=[empty.pk])),'No completed runs in this range')
        run=self.make_run();self.complete(run,self.returned(run))
        selected=self.report(sections=['monthly.D1.electron_flatness_symmetry'])
        self.assertEqual(len(selected.payload['groups']),1)
