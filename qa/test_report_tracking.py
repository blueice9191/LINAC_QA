from datetime import date
from copy import deepcopy
from django.core.exceptions import ValidationError
from django.test import TestCase
from .models import WorkbookTemplate,TrendReportSnapshot
from .tracking_review import review_template,confirm_tracking
from .workbook_report_services import create_report
from .workbook_services import latest_version,private_path,mutate_template
from .workbook_extraction import catalog_fields,catalog_for_workbook
from .workbook_qa_services import start_workbook
from .report_tracking import apply_policy


class CurrentReportTrackingTests(TestCase):
    def setUp(self):
        from .test_tracking_review import TrackingReviewTests
        TrackingReviewTests.setUp(self)

    def make_run(self):
        run=start_workbook(self.user,machine_id=self.machine.pk,source_id=latest_version(self.template).pk,run_date=date(2026,11,1),label='Historical run')
        path=private_path(run.working_path);__import__('os').utime(path,ns=(run.initial_mtime_ns+1000000,run.initial_mtime_ns+1000000))
        return run

    def report(self,**kwargs):
        return create_report(self.user,machine_id=self.machine.pk,from_month=date(2026,11,1),to_month=date(2026,11,1),sections=[],**kwargs)

    def test_default_selection_excludes_retired_historical_field_and_freezes_policy(self):
        run=self.make_run();original=private_path(run.working_path).read_bytes()
        historical=self.report(use_current_tracking=False);frozen=deepcopy(historical.payload)
        review=review_template(self.user,self.template.pk);selected={f['excel_name'] for f in catalog_fields(review['full'])}-{self.field}
        confirm_tracking(self.user,self.template.pk,review['token'],selected,'No longer selected',True)
        current=self.report()
        self.assertNotIn(self.field,{s['name'] for g in current.payload['groups'] for s in g['series']})
        self.assertTrue(any(s['name']==self.field for g in historical.payload['groups'] for s in g['series']))
        self.assertEqual(current.payload['tracking_policy']['mode'],'current_template')
        self.assertGreater(current.payload['tracking_policy']['excluded_field_observations'],0)
        self.assertFalse(any(i['item']==self.field and 'unregistered' in i['state'] for i in current.payload['issues']))
        historical.refresh_from_db();self.assertEqual(historical.payload,frozen);self.assertEqual(private_path(run.working_path).read_bytes(),original)
        old_policy=deepcopy(current.payload['tracking_policy']);review=review_template(self.user,self.template.pk)
        confirm_tracking(self.user,self.template.pk,review['token'],{f['excel_name'] for f in catalog_fields(review['full'])},'Restore',True)
        current.refresh_from_db();self.assertEqual(current.payload['tracking_policy'],old_policy)

    def test_active_scoped_template_choice_and_explicit_historical_mode(self):
        self.make_run();other=mutate_template(self.user,'duplicate',template_id=self.template.pk,revision=self.template.revision,name='Other',reason='Test')
        with self.assertRaises(ValidationError):self.report()
        self.assertEqual(self.report(tracking_template=self.template.pk).payload['tracking_policy']['template_id'],self.template.pk)
        WorkbookTemplate.objects.filter(pk=self.template.pk).update(is_active=False)
        with self.assertRaises(ValidationError):self.report(tracking_template=self.template.pk)
        self.assertEqual(self.report(use_current_tracking=False).payload['tracking_policy']['mode'],'historical_workbooks')
        WorkbookTemplate.objects.filter(pk=other.pk).update(is_active=False)
        with self.assertRaises(ValidationError):self.report()

    def test_incompatible_metadata_and_missing_definitions_are_not_guessed(self):
        catalog=catalog_for_workbook(self.source);target=deepcopy(catalog)
        field=next(f for g in target['groups'] for f in g['members'] if f['excel_name']==self.field);field['unit']='unexpected unit'
        filtered,issues,_=apply_policy(catalog,{'catalog':target},[])
        self.assertNotIn(self.field,{f['excel_name'] for f in catalog_fields(filtered)})
        self.assertTrue(any('incompatible field' in i['state'] for i in issues))
        missing=deepcopy(catalog)
        for group in missing['groups']:group['members']=[f for f in group['members'] if f['excel_name']!=self.field]
        _,issues,_=apply_policy(missing,{'catalog':catalog},[]);self.assertTrue(any('not registered' in i['state'] for i in issues))

    def test_form_default_and_policy_disclosure(self):
        from django.urls import reverse
        self.client.force_login(self.user);page=self.client.get(reverse('workbook_trend_choose',args=[self.machine.pk]))
        self.assertTrue(page.context['form']['use_current_tracking'].value())
        self.assertEqual(int(page.context['form']['tracking_template'].value()),self.template.pk)
        self.make_run();report=self.report();response=self.client.get(reverse('workbook_trend_report',args=[report.pk]))
        self.assertContains(response,'Tracking: current template')
        generated=self.client.post(reverse('workbook_trend_choose',args=[self.machine.pk]),{'from_month':'2026-11','to_month':'2026-11','included_runs':[str(report.payload['runs'][0]['id'])],'use_current_tracking':'on','tracking_template':str(self.template.pk)})
        self.assertEqual(generated.status_code,302)
        self.assertEqual(TrendReportSnapshot.objects.latest('pk').payload['tracking_policy']['mode'],'current_template')

    def test_unselected_registered_labels_do_not_become_unknown_evidence(self):
        from .workbook_extraction import extract_saved
        catalog=catalog_for_workbook(self.source)
        filtered,_,_=apply_policy(catalog,{'catalog':catalog},['not-selected'])
        self.assertEqual(extract_saved(self.source,filtered)['unknown_names'],[])
