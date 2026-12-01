from datetime import date
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile,ZipInfo
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError, PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError,transaction
from django.test import SimpleTestCase,TestCase,Client
from django.urls import reverse
from .marked_workbooks import build_prepared,scan_marked,package_data
from .historical_matching import plan_import,prepare_import,read_date
from .historical_imports import preview,commit,source_bytes,effective_plan
from .models import Site,Machine,WorkbookQARecord,HistoricalWorkbookImport,QABook,AuditEvent
from .workbook_services import mutate_template,latest_version,private_path


def fixture(*,named=False,shift=0,sheet='Output',missing=False):
    out=BytesIO();col=lambda n:chr(65+n+shift)
    def text(c,r,value,style=0):return f'<c r="{col(c)}{r+shift}" s="{style}" t="inlineStr"><is><t>{value}</t></is></c>'
    rows=[]
    content=[text(0,1,'E. Output Measurements',1),text(0,2,'Date:')+f'<c r="{col(1)}{2+shift}" s="3"><v>46329</v></c>',text(0,3,'Physicist:')+text(1,3,'Test physicist',2),text(0,4,'Energy')+text(1,4,'Normalized ratio'),text(0,5,'6X')+(f'<c r="{col(1)}{5+shift}" s="2"><f>1+0.01</f><v>1.01</v></c>' if not missing else ''),text(0,6,'10X')+f'<c r="{col(1)}{6+shift}" s="2"><v>0.99</v></c>']
    for r,c in enumerate(content,1):rows.append(f'<row r="{r+shift}">{c}</row>')
    with ZipFile(out,'w') as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
        z.writestr('xl/workbook.xml',f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="{sheet}" sheetId="1" r:id="r1"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Target="worksheets/sheet1.xml"/><Relationship Id="external" Target="file:///preserve.xlsx" TargetMode="External" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/externalLinkPath"/></Relationships>')
        z.writestr('xl/styles.xml','<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFF0000"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FF7030A0"/></patternFill></fill></fills><cellXfs count="4"><xf fillId="0" numFmtId="0"/><xf fillId="1" numFmtId="0"/><xf fillId="2" numFmtId="0"/><xf fillId="2" numFmtId="14"/></cellXfs></styleSheet>')
        z.writestr('xl/worksheets/sheet1.xml','<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+''.join(rows)+'</sheetData></worksheet>')
        z.writestr('xl/drawings/native.bin',b'original controls and image data')
    fixed=BytesIO()
    with ZipFile(BytesIO(out.getvalue())) as original,ZipFile(fixed,'w') as stable:
        for name in original.namelist():stable.writestr(ZipInfo(name,date_time=(2026,1,1,0,0,0)),original.read(name))
    data=fixed.getvalue()
    return build_prepared(data,scan_marked(data))[0] if named else data


class MatchingTests(SimpleTestCase):
    def test_photon_aliases_preserve_energy_and_fff_identity(self):
        from .historical_matching import normalize
        for value in ['6x','6MV','6 MV','6X','6mV','6Mv']:
            self.assertEqual(normalize(value),'6x')
        for value in ['6xFFF','6FFF','6MV FFF','6XFFF','6X FFF','6 MV FFF','6mv fff']:
            self.assertEqual(normalize(value),'6xfff')
        for value in ['6MeV','6e','6','10X','6FFF']:
            self.assertNotEqual(normalize(value),normalize('6X'))
        source=fixture();out=BytesIO()
        with ZipFile(BytesIO(source)) as z,ZipFile(out,'w') as saved:
            for info in z.infolist():saved.writestr(info,z.read(info.filename).replace(b'>6X<',b'>6 MV<') if info.filename.endswith('sheet1.xml') else z.read(info.filename))
        plan=plan_import(fixture(named=True),out.getvalue())
        self.assertTrue(any(f['binding']=="'Output'!$B$5" for f in plan['fields']))

    def test_shift_rename_missing_and_exact_preservation(self):
        source=fixture(shift=3,sheet='Old readings',missing=True);plan=plan_import(fixture(named=True),source)
        self.assertEqual(plan['sheet_pairs'],{'Output':'Old readings'})
        self.assertEqual(plan['date'],'2026-11-03')
        self.assertTrue(any(not f['binding'] for f in plan['fields']))
        self.assertTrue(any(f['binding']=="'Old readings'!$E$9" for f in plan['fields']))
        result,manifest=prepare_import(source,plan,{f['name']:f['binding'] for f in plan['fields']})
        with ZipFile(BytesIO(source)) as before,ZipFile(BytesIO(result)) as after:
            for p in ['xl/worksheets/sheet1.xml','xl/styles.xml','xl/drawings/native.bin']:self.assertEqual(before.read(p),after.read(p))
        self.assertGreater(manifest['names_added'],0)
        _,_,bindings,_=package_data(result)
        self.assertTrue(all(cell!='E8' for sheet,cell in bindings.values()))

    def test_names_retained_invalid_binding_and_source_rejected(self):
        source=fixture(named=True);plan=plan_import(source,source);bindings={f['name']:f['binding'] for f in plan['fields']}
        result,manifest=prepare_import(source,plan,bindings);self.assertEqual(manifest['names_added'],0)
        key=next(iter(bindings));bindings[key]="'Output'!$B$6"
        with self.assertRaises(ValidationError):prepare_import(source,plan,bindings)
        with self.assertRaises(ValidationError):prepare_import(fixture(shift=1),plan,{})
        plan=plan_import(source,fixture());bindings={f['name']:f['binding'] for f in plan['fields']};bindings[key]="'Output'!$XFD$999"
        with self.assertRaises(ValidationError):prepare_import(fixture(),plan,bindings)

    def test_ambiguous_renamed_sheets_are_not_guessed(self):
        from .historical_matching import pair_sheets
        template=package_data(fixture())[0];a=package_data(fixture(sheet='Old A'))[0][0];b=package_data(fixture(sheet='Old B'))[0][0]
        self.assertEqual(pair_sheets(template,[a,b]),{})
        self.assertEqual(read_date(fixture(),'Output','B2'),'2026-11-03')
        self.assertIsNone(read_date(fixture(),'Output','B6'))

    def test_date_epoch_error_and_missing_styles_are_explicit(self):
        def replace(data,part,fn):
            out=BytesIO()
            with ZipFile(BytesIO(data)) as z,ZipFile(out,'w') as saved:
                for info in z.infolist():saved.writestr(info,fn(z.read(info.filename)) if info.filename==part else z.read(info.filename))
            return out.getvalue()
        shifted=replace(fixture(),'xl/workbook.xml',lambda b:b.replace(b'<sheets>',b'<workbookPr date1904="1"/><sheets>'))
        self.assertEqual(read_date(shifted,'Output','B2'),'2030-11-04')
        error=replace(fixture(),'xl/worksheets/sheet1.xml',lambda b:b.replace(b's="3"><v>46329</v>',b's="3" t="e"><v>#REF!</v>'))
        self.assertIsNone(read_date(error,'Output','B2'))
        from .test_workbook_templates import workbook_bytes
        with self.assertRaises(ValidationError):plan_import(fixture(named=True),workbook_bytes())


class HistoricalImportTests(TestCase):
    def test_shelf_uses_run_date_and_season_not_import_time(self):
        from .workbook_qa_services import start_workbook
        records=[]
        for month in [11,3,7,1]:
            records.append(start_workbook(self.user,machine_id=self.machine.pk,source_id=latest_version(self.master).pk,run_date=date(2026,month,3),label=f'Month {month}'))
        page=self.client.get(reverse('dashboard')+f'?linac={self.machine.pk}&book={records[0].book_id}')
        self.assertEqual([r.run_date.month for r in page.context['runs']],[11,7,3,1])
        for season in ['spring','summer','autumn','winter']:self.assertContains(page,'qa-paper--'+season)

    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory());self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('admin');self.user=U.objects.create_user('editor');self.peer=U.objects.create_user('peer');self.outside=U.objects.create_user('outside')
        self.site=Site.objects.create(name='Site');self.site.members.add(self.user,self.peer)
        self.machine=Machine.objects.create(site=self.site,name='Linac',serial='123');self.machine.users.add(self.user,self.peer)
        golden=mutate_template(self.admin,'add',name='Golden',frequency='monthly',data=fixture(named=True),filename='Master.xlsx',reason='Test')
        self.master=mutate_template(self.user,'inherit',template_id=golden.pk,revision=1,machine_id=self.machine.pk,name='Monthly master',reason='Test')
        self.client.force_login(self.user)
    def preview(self,count=1):
        return preview(self.user,self.machine,latest_version(self.master).pk,[SimpleUploadedFile(f'Old{n}.xlsx',fixture(shift=3,sheet='Old readings')) for n in range(count)])
    def reviews(self,batch):
        result={}
        for i in HistoricalWorkbookImport.objects.filter(batch=batch):
            plan=effective_plan(i)
            result[i.pk]={'include':True,'plan_token':plan['review_token'],'date':date(2026,11,3),'reason':'','bindings':{f['name']:f['binding'] for f in plan['fields']}}
        return result
    def test_repeat_filing_report_eligibility_original_and_delete(self):
        batch=self.preview(2);reviews=self.reviews(batch);records=commit(self.user,self.machine,batch,reviews,True)
        self.assertEqual(len(records),2);self.assertEqual(QABook.objects.get().label,'2026')
        self.assertIn('/2026/Monthly_2026_11_03/',records[0].working_path);self.assertIn('/Monthly_2026_11_03_No2/',records[1].working_path)
        self.assertTrue(all(Path(r.working_path).name=='QA_2026_11.xlsx' for r in records))
        item=HistoricalWorkbookImport.objects.get(record=records[0]);self.assertEqual(source_bytes(item),fixture(shift=3,sheet='Old readings'))
        from .workbook_report_services import create_report
        report=create_report(self.user,use_current_tracking=False,machine_id=self.machine.pk,from_month=date(2026,11,1),to_month=date(2026,11,1),sections=[])
        self.assertEqual(len(report.payload['runs']),2)
        with self.assertRaises(DatabaseError),transaction.atomic():HistoricalWorkbookImport.objects.filter(pk=item.pk).update(review={})
        from .deletion_services import delete_qa,deletion_token,affected_reports
        rawpath=private_path(item.relative_path)
        with self.captureOnCommitCallbacks(execute=True):delete_qa(self.user,records[0].pk,confirmed=True,token=deletion_token(records[0],affected_reports(records[0])))
        self.assertFalse(rawpath.exists());self.assertFalse(HistoricalWorkbookImport.objects.filter(pk=item.pk).exists())
        self.assertTrue(HistoricalWorkbookImport.objects.filter(record=records[1]).exists())
    def test_batch_failure_rolls_back_all_files_and_records(self):
        batch=self.preview(2);reviews=self.reviews(batch);before=set(Path(self.storage).rglob('*.xlsx'))
        from .historical_imports import audit
        def fail(user,action,*a,**kw):
            if action=='historical_import.completed' and WorkbookQARecord.objects.count()==2:raise RuntimeError('audit failed')
            return audit(user,action,*a,**kw)
        with patch('qa.historical_imports.audit',side_effect=fail),self.assertRaises(RuntimeError):commit(self.user,self.machine,batch,reviews,True)
        self.assertFalse(WorkbookQARecord.objects.exists());self.assertFalse(QABook.objects.exists());self.assertEqual(set(Path(self.storage).rglob('*.xlsx')),before)
    def test_permissions_stale_template_and_confirm(self):
        url=reverse('historical_upload',args=[self.machine.pk]);self.assertContains(self.client.get(url),'Import Spreadsheet')
        for actor in [self.admin,self.outside]:
            self.client.force_login(actor);self.assertEqual(self.client.get(url).status_code,403)
        batch=self.preview();reviews=self.reviews(batch)
        from .historical_imports import batch_items
        with self.assertRaises(PermissionDenied):batch_items(self.peer,self.machine,batch)
        with self.assertRaises(ValidationError):commit(self.user,self.machine,batch,reviews,False)
        self.master.is_active=False;self.master.save(update_fields=['is_active'])
        with self.assertRaises(ValidationError):commit(self.user,self.machine,batch,reviews,True)
        self.master.is_active=True;self.master.save(update_fields=['is_active'])
        from .master_workbooks import master_working
        _,master_path,_=master_working(self.user,self.master.pk)
        master_path.write_bytes(fixture(named=True,shift=1))
        with self.assertRaises(ValidationError):commit(self.user,self.machine,batch,reviews,True)
        self.assertFalse(WorkbookQARecord.objects.exists())
    def test_upload_review_http_and_csrf(self):
        url=reverse('historical_upload',args=[self.machine.pk])
        secure=Client(enforce_csrf_checks=True);secure.force_login(self.user)
        self.assertEqual(secure.post(url,{}).status_code,403)
        response=self.client.post(url,{'source':latest_version(self.master).pk,'files':[SimpleUploadedFile('Old.xlsx',fixture())]})
        self.assertEqual(response.status_code,302);page=self.client.get(response.url);self.assertContains(page,'Review historical import')
        item=HistoricalWorkbookImport.objects.get();form=page.context['form'];data={}
        for key in form.fields:data[key]=form[key].value() or ''
        data.update(confirmed='on',**{f'i{item.pk}_include':'on'})
        response=self.client.post(response.url,data);self.assertEqual(response.status_code,302)
        self.assertEqual(WorkbookQARecord.objects.count(),1)

    def test_date_override_source_integrity_and_template_change(self):
        batch=self.preview();reviews=self.reviews(batch);item=HistoricalWorkbookImport.objects.get(batch=batch)
        reviews[item.pk]['date']=date(2025,12,4)
        with self.assertRaises(ValidationError):commit(self.user,self.machine,batch,reviews,True)
        reviews[item.pk]['reason']='Verified output date correction during historical review'
        original=source_bytes(item);private_path(item.relative_path).write_bytes(b'changed')
        with self.assertRaises(ValidationError):commit(self.user,self.machine,batch,reviews,True)
        private_path(item.relative_path).write_bytes(original)
        records=commit(self.user,self.machine,batch,reviews,True)
        self.assertEqual(records[0].book.label,'2025');self.assertEqual(records[0].period,date(2025,12,1))
        self.assertEqual(Path(records[0].working_path).name,'QA_2025_12.xlsx')
        item.refresh_from_db();self.assertEqual(item.review['date_reason'],reviews[item.pk]['reason'])
        with self.assertRaises(ValidationError):commit(self.user,self.machine,batch,reviews,True)
        with self.assertRaises(DatabaseError),transaction.atomic():HistoricalWorkbookImport.objects.filter(pk=item.pk).delete()

    def test_upload_rejects_other_extensions_and_membership_loss(self):
        with self.assertRaises(ValidationError):preview(self.user,self.machine,latest_version(self.master).pk,[SimpleUploadedFile('old.xls',fixture())])
        self.assertFalse(HistoricalWorkbookImport.objects.exists())
        batch=self.preview();self.site.members.remove(self.user)
        with self.assertRaises(PermissionDenied):commit(self.user,self.machine,batch,self.reviews(batch),True)
        self.assertFalse(WorkbookQARecord.objects.exists())

    def test_legacy_pending_preview_uses_current_normalization_and_retains_original(self):
        import uuid
        from hashlib import sha256
        from .historical_imports import batch_items
        from .workbook_services import read_version
        source=fixture();out=BytesIO()
        with ZipFile(BytesIO(source)) as z,ZipFile(out,'w') as saved:
            for info in z.infolist():
                data=z.read(info.filename)
                if info.filename.endswith('sheet1.xml'):
                    data=data.replace(b'</sheetData>',b'<row r="9"><c r="F9" t="str"><f>IF(1,"Yes","No")</f><v>Yes</v></c></row></sheetData>')
                saved.writestr(info,data)
        raw=out.getvalue();version=latest_version(self.master);old_plan=plan_import(read_version(version),raw)
        rel=f'_History/Imports/{uuid.uuid4().hex}/source.xlsx';p=private_path(rel);p.parent.mkdir(parents=True);p.write_bytes(raw)
        item=HistoricalWorkbookImport.objects.create(batch=uuid.uuid4(),machine=self.machine,template_version=version,created_by=self.user,relative_path=rel,sha256=sha256(raw).hexdigest(),size=len(raw),original_filename='Legacy.xlsx',plan=old_plan)
        current=batch_items(self.user,self.machine,item.batch)[0];self.assertTrue(current.plan['normalization']['cells'])
        self.assertEqual(source_bytes(current),raw);item.refresh_from_db();self.assertNotIn('normalization',item.plan)
        reviews=self.reviews(item.batch);reviews[item.pk]['plan_token']='outdated'
        with self.assertRaises(ValidationError):commit(self.user,self.machine,item.batch,reviews,True)
        records=commit(self.user,self.machine,item.batch,self.reviews(item.batch),True)
        sheet=package_data(private_path(records[0].working_path).read_bytes())[0][0]
        self.assertEqual(sheet['text']['F9'],'Pass');item.refresh_from_db()
        self.assertEqual(item.review['normalization']['version'],'legacy-labels-v1');self.assertEqual(source_bytes(item),raw)

    def test_cancel_discards_pending_files_with_permissions_csrf_and_audit(self):
        from .historical_imports import cancel_preview
        batch=self.preview(2);items=list(HistoricalWorkbookImport.objects.filter(batch=batch));paths=[private_path(i.relative_path) for i in items]
        url=reverse('historical_cancel',args=[self.machine.pk,batch])
        self.assertEqual(self.client.get(url).status_code,405)
        secure=Client(enforce_csrf_checks=True);secure.force_login(self.user);self.assertEqual(secure.post(url,{}).status_code,403)
        with self.assertRaises(PermissionDenied):cancel_preview(self.peer,self.machine,batch)
        self.assertContains(self.client.get(reverse('historical_review',args=[self.machine.pk,batch])),'Cancel import')
        with self.captureOnCommitCallbacks(execute=True):response=self.client.post(url,{})
        self.assertEqual(response.status_code,302);self.assertFalse(HistoricalWorkbookImport.objects.filter(batch=batch).exists())
        self.assertTrue(all(not p.exists() for p in paths));self.assertFalse(WorkbookQARecord.objects.exists())
        self.assertTrue(AuditEvent.objects.filter(action='historical_import.canceled').exists())

    def test_cancel_preserves_completed_sources_and_rolls_back_failed_audit(self):
        from .historical_imports import cancel_preview
        batch=self.preview(2);reviews=self.reviews(batch);ids=list(reviews);reviews[ids[1]]['include']=False
        records=commit(self.user,self.machine,batch,reviews,True);completed=HistoricalWorkbookImport.objects.get(record=records[0]);pending=HistoricalWorkbookImport.objects.get(pk=ids[1]);pending_path=private_path(pending.relative_path)
        with patch('qa.historical_imports.audit',side_effect=RuntimeError('audit failure')):
            with self.assertRaises(RuntimeError):cancel_preview(self.user,self.machine,batch)
        self.assertTrue(pending_path.exists());self.assertTrue(HistoricalWorkbookImport.objects.filter(pk=pending.pk).exists())
        with self.captureOnCommitCallbacks(execute=True):cancel_preview(self.admin,self.machine,batch)
        self.assertFalse(pending_path.exists());self.assertTrue(HistoricalWorkbookImport.objects.filter(pk=completed.pk).exists())
        self.assertTrue(private_path(completed.relative_path).exists());self.assertTrue(private_path(records[0].working_path).exists())

    def test_import_missing_heading_retains_original_and_records_insertion(self):
        from .test_import_labels import remove_heading
        original=remove_heading(fixture())
        batch=preview(self.user,self.machine,latest_version(self.master).pk,[SimpleUploadedFile('No-heading.xlsx',original)])
        item=HistoricalWorkbookImport.objects.get(batch=batch);reviews=self.reviews(batch)
        records=commit(self.user,self.machine,batch,reviews,True)
        sheets,_,bindings,_=package_data(private_path(records[0].working_path).read_bytes())
        self.assertTrue(any(s['name']=='QA Section Labels' for s in sheets))
        item.refresh_from_db();self.assertEqual(item.review['label_insertions']['added'],1)
        self.assertEqual(source_bytes(item),original)
