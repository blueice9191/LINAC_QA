from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
from datetime import date
from tempfile import TemporaryDirectory
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied,ValidationError
from django.test import TestCase,Client
from django.urls import reverse
from .models import Site,Machine,WorkbookTemplateVersion
from .test_preparation import marked_book
from .marked_workbooks import scan_marked,build_prepared,embedded_catalog
from .tracking_review import review_template,confirm_tracking
from .master_workbooks import master_working
from .workbook_services import mutate_template,latest_version,read_version,private_path
from .workbook_extraction import extract_saved,catalog_for_workbook,catalog_fields
from .workbook_qa_services import start_workbook


class TrackingReviewTests(TestCase):
    def setUp(self):
        self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.enterContext(TemporaryDirectory())))
        U=get_user_model();self.admin=U.objects.create_superuser('admin');self.user=U.objects.create_user('reviewer');self.peer=U.objects.create_user('peer');self.outside=U.objects.create_user('outside')
        self.site=Site.objects.create(name='Tracking test');self.site.members.add(self.user,self.peer)
        self.machine=Machine.objects.create(site=self.site,name='Linac',serial='TEST');self.machine.users.add(self.user,self.peer)
        self.source=build_prepared(marked_book(),scan_marked(marked_book()))[0]
        gold=mutate_template(self.admin,'add',name='Golden',frequency='monthly',data=self.source,filename='test.xlsx',reason='Test')
        self.template=mutate_template(self.user,'inherit',template_id=gold.pk,revision=gold.revision,machine_id=self.machine.pk,name='Master',reason='Test')
        self.field='QA_Monthly_C2_0001'

    def submit(self,review,selected):
        return confirm_tracking(self.user,self.template.pk,review['token'],selected,'Retire unused test energy',True)

    def test_retirement_restore_exact_parts_and_old_qa_unchanged(self):
        _,old_master,_=master_working(self.user,self.template.pk)
        qa=start_workbook(self.user,machine_id=self.machine.pk,source_id=latest_version(self.template).pk,run_date=date(2026,11,1),label='Earlier QA')
        old=private_path(qa.working_path).read_bytes();version=latest_version(self.template);before=read_version(version)
        review=review_template(self.user,self.template.pk);selected={f['excel_name'] for f in catalog_fields(review['full'])}-{self.field}
        saved=self.submit(review,selected);new=read_version(latest_version(saved));cat=embedded_catalog(new)
        self.assertNotIn(self.field,{f['excel_name'] for f in catalog_fields(cat)})
        self.assertIn(self.field,{e['field']['excel_name'] for e in cat['retired_tracking']})
        self.assertNotIn(self.field,extract_saved(new,catalog_for_workbook(new))['unknown_names'])
        self.assertEqual(private_path(qa.working_path).read_bytes(),old);self.assertEqual(read_version(version),before)
        with ZipFile(BytesIO(before)) as a,ZipFile(BytesIO(new)) as b:
            self.assertEqual(a.namelist(),b.namelist())
            for part in a.namelist():
                if part!='customXml/qaCatalog.xml':self.assertEqual(a.read(part),b.read(part),part)
        review=review_template(self.user,self.template.pk);self.submit(review,{f['excel_name'] for f in catalog_fields(review['full'])})
        restored=read_version(latest_version(saved));self.assertIn(self.field,{f['excel_name'] for f in catalog_fields(embedded_catalog(restored))})

    def test_saved_file_revision_and_actor_staleness(self):
        _,path,_=master_working(self.user,self.template.pk)
        review=review_template(self.user,self.template.pk);selected={f['excel_name'] for f in catalog_fields(review['full'])}
        changed=BytesIO()
        with ZipFile(BytesIO(self.source)) as z,ZipFile(changed,'w') as out:
            for info in z.infolist():out.writestr(info,z.read(info.filename).replace(b'<v>2.1</v>',b'<v>2.2</v>') if info.filename=='xl/worksheets/sheet1.xml' else z.read(info.filename))
        path.write_bytes(changed.getvalue())
        with self.assertRaisesMessage(ValidationError,'changed after review'):self.submit(review,selected)
        review=review_template(self.user,self.template.pk)
        with self.assertRaises(ValidationError):confirm_tracking(self.peer,self.template.pk,review['token'],selected,'Test',True)
        mutate_template(self.user,'edit',template_id=self.template.pk,revision=self.template.revision,name='Changed',reason='Test')
        with self.assertRaises(ValidationError):self.submit(review,selected)

    def test_permissions_csrf_confirmation_and_tampered_selection(self):
        with self.assertRaises(PermissionDenied):review_template(self.outside,self.template.pk)
        self.client.force_login(self.user);url=reverse('template_tracking',args=[self.template.pk]);self.assertContains(self.client.get(url),'Update Tracking Items')
        csrf=Client(enforce_csrf_checks=True);csrf.force_login(self.user);self.assertEqual(csrf.post(url,{}).status_code,403)
        review=review_template(self.user,self.template.pk)
        with self.assertRaises(ValidationError):self.submit(review,{'QA_Monthly_UNREVIEWED_0001'})
        with self.assertRaises(ValidationError):confirm_tracking(self.user,self.template.pk,review['token'],[], 'Test',False)
        self.site.members.remove(self.user)
        with self.assertRaises(PermissionDenied):review_template(self.user,self.template.pk)

    def test_attribution_pinned_and_post_redirect(self):
        review=review_template(self.user,self.template.pk)
        self.client.force_login(self.user);response=self.client.post(reverse('template_tracking',args=[self.template.pk]),{'token':review['token'],'reason':'Retire measurements','confirm':'on','selected':[]})
        self.assertEqual(response.status_code,302)
        cat=embedded_catalog(read_version(latest_version(self.template)));self.assertTrue(review['pinned'].issubset({f['excel_name'] for f in catalog_fields(cat)}))

    def test_late_master_change_rolls_back_snapshot_and_file_writes(self):
        _,path,_=master_working(self.user,self.template.pk)
        review=review_template(self.user,self.template.pk)
        before=set(path.parent.glob('*.xlsx'));versions=WorkbookTemplateVersion.objects.count()
        altered=BytesIO()
        with ZipFile(BytesIO(self.source)) as original,ZipFile(altered,'w') as target:
            for info in original.infolist():target.writestr(info,original.read(info.filename).replace(b'<v>2.1</v>',b'<v>2.3</v>') if info.filename=='xl/worksheets/sheet1.xml' else original.read(info.filename))
        path.write_bytes(altered.getvalue())
        with self.assertRaisesMessage(ValidationError,'changed after review'):
            mutate_template(self.user,'edit',template_id=self.template.pk,revision=self.template.revision,name=self.template.name,data=self.source,filename='test.xlsx',reason='Test',expected_master_sha=sha256(review['data']).hexdigest())
        self.assertEqual(WorkbookTemplateVersion.objects.count(),versions);self.assertEqual(set(path.parent.glob('*.xlsx')),before)
