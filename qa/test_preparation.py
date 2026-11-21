from copy import deepcopy
import json
from datetime import date
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import DatabaseError,transaction
from django.test import TestCase,SimpleTestCase
from django.urls import reverse
from .marked_workbooks import scan_marked,build_prepared,exclude_new_fields,embedded_catalog,heading
from .preparation_services import upload_marked,generate_prepared
from .preparation_forms import PreparationReviewForm
from .workbook_extraction import catalog_for_workbook,extract_saved
from .workbook_services import mutate_template,latest_version,read_version
from .workbook_qa_services import start_workbook
from .workbook_report_views import available_sections
from .models import PreparationSource,PreparedWorkbook,Site,Machine,AuditEvent


def marked_book():
    out=BytesIO()
    with ZipFile(out,'w') as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        z.writestr('_rels/.rels','<Relationships/>')
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="s1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="C. Photon Tests" sheetId="1" r:id="s1"/></sheets><definedNames><definedName name="QA_Monthly_C2_0001">\'C. Photon Tests\'!$B$3</definedName></definedNames></workbook>')
        z.writestr('xl/styles.xml','<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFF0000"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FF7030A0"/></patternFill></fill></fills><cellXfs count="3"><xf fillId="0"/><xf fillId="1"/><xf fillId="2"/></cellXfs></styleSheet>')
        z.writestr('xl/worksheets/sheet1.xml','''<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" s="1" t="inlineStr"><is><t>C1. Flatness and Symmetry: To assess the beam</t></is></c><c r="B1" s="1"/><c r="C1" s="1"/><c r="D1" s="1"/></row><row r="2"><c r="A2" t="inlineStr"><is><t>Date:</t></is></c><c r="B2" s="2"><v>46294</v></c><c r="C2" s="2"/></row><row r="3"><c r="A3" t="inlineStr"><is><t>X flatness (%)</t></is></c><c r="B3" s="2"><f>2.1</f><v>2.1</v></c></row><row r="4"><c r="A4" t="inlineStr"><is><t>Outcome</t></is></c><c r="B4" s="2" t="inlineStr"><is><t>Pass</t></is></c></row></sheetData><mergeCells count="1"><mergeCell ref="A1:D1"/></mergeCells></worksheet>''')
        z.writestr('xl/drawings/preserved.bin',b'Native object bytes must remain identical')
    return out.getvalue()


class MarkedWorkbookEngineTests(SimpleTestCase):
    def replace_part(self,data,part,transform):
        target=BytesIO()
        with ZipFile(BytesIO(data)) as z,ZipFile(target,'w') as saved:
            for info in z.infolist():saved.writestr(info,transform(z.read(info.filename)) if info.filename==part else z.read(info.filename))
        return target.getvalue()

    def test_changed_test_meaning_preserves_identity_but_requires_semantic_review(self):
        data=self.replace_part(marked_book(),'xl/worksheets/sheet1.xml',lambda b:b.replace(b'Flatness and Symmetry',b'Imaging geometry'))
        plan=scan_marked(data);field=next(f for f in plan['fields'] if f['name']=='QA_Monthly_C2_0001')
        self.assertTrue(field['existing']);self.assertTrue(field['needs_review'])
        form=PreparationReviewForm(plan=plan);self.assertTrue(any(row['item']['name']==field['name'] for row in form.field_rows))
        self.assertNotEqual(plan['sections'][0]['group_id'],'monthly.C2.photon_flatness_symmetry')

    def test_malformed_embedded_catalog_is_rejected_without_legacy_fallback(self):
        data=marked_book();prepared,_=build_prepared(data,scan_marked(data))
        invalid=self.replace_part(prepared,'customXml/qaCatalog.xml',lambda b:b.replace(b'"naming_section":"C1"',b'"naming_section":null'))
        with self.assertRaises(ValidationError):catalog_for_workbook(invalid)

    def test_repurposed_prepared_section_does_not_silently_reuse_old_semantics(self):
        source=marked_book();prepared,_=build_prepared(source,scan_marked(source))
        changed=self.replace_part(prepared,'xl/worksheets/sheet1.xml',lambda b:b.replace(b'Flatness and Symmetry',b'Imaging geometry'))
        plan=scan_marked(changed);field=next(f for f in plan['fields'] if f['name']=='QA_Monthly_C2_0001')
        self.assertTrue(field['existing']);self.assertTrue(field['needs_review'])
        self.assertNotEqual(plan['sections'][0]['group_id'],embedded_catalog(prepared)['groups'][0]['group_id'])

    def test_names_preserved_merged_labels_shortened_fills_cleared_and_cells_unchanged(self):
        data=marked_book();plan=scan_marked(data)
        self.assertEqual(plan['counts'],{'sections':1,'fields':4,'new_fields':3,'preserved_fields':1})
        self.assertEqual(plan['sections'][0]['label_name'],'QA_Monthly_C1_Label')
        self.assertEqual(plan['sections'][0]['label'],'Flatness and Symmetry')
        clean,proof=build_prepared(data,plan)
        with ZipFile(BytesIO(data)) as a,ZipFile(BytesIO(clean)) as b:
            self.assertEqual(a.read('xl/drawings/preserved.bin'),b.read('xl/drawings/preserved.bin'))
            self.assertIn(b'To assess the beam',b.read('xl/worksheets/sheet1.xml'))
            self.assertIn(b'QA_Monthly_C2_0001',b.read('xl/workbook.xml'))
        cat=catalog_for_workbook(clean);values=extract_saved(clean,cat)
        self.assertEqual(values['fields']['QA_Monthly_C2_0001']['value'],2.1)
        self.assertEqual(values['unknown_names'],[])
        self.assertEqual(len(cat['groups']),1)
        self.assertNotIn('To assess',cat['groups'][0]['display_label'])

    def test_repreparing_clean_workbook_adds_no_names_and_exclusions_do_not_remove_old_ids(self):
        data=marked_book();plan=exclude_new_fields(scan_marked(data),{('C. Photon Tests','C2')})
        clean,_=build_prepared(data,plan);again=scan_marked(clean)
        self.assertEqual(again['counts']['new_fields'],0);self.assertEqual(again['new_names'],{})
        second,_=build_prepared(clean,again)
        self.assertEqual(len(extract_saved(second,catalog_for_workbook(second))['fields']),3)
        with self.assertRaises(ValidationError):exclude_new_fields(plan,{('C. Photon Tests','B3')})
        changed=deepcopy(plan);changed['source_sha256']='wrong'
        with self.assertRaises(ValidationError):build_prepared(data,changed)

    def test_reviewed_title_overrides_description_and_abbreviations_are_preserved(self):
        data=marked_book();plan=scan_marked(data);plan['sections'][0]['label']='Photon constancy'
        clean,_=build_prepared(data,plan)
        self.assertEqual(catalog_for_workbook(clean)['groups'][0]['display_label'],'C1 · Photon constancy')
        description_only=self.replace_part(clean,'xl/worksheets/sheet1.xml',lambda b:b.replace(b'To assess the beam',b'To assess a revised setup'))
        self.assertEqual(catalog_for_workbook(description_only)['groups'][0]['display_label'],'C1 · Photon constancy')
        repeated,_=build_prepared(clean,scan_marked(clean))
        self.assertEqual(embedded_catalog(repeated)['groups'][0]['members'],embedded_catalog(clean)['groups'][0]['members'])
        self.assertEqual(heading('B9. Radiation Field Vs. Light Field Coincidence')[1],'Radiation Field Vs. Light Field Coincidence')
        self.assertEqual(heading('B4. 1. Symmetric Field: To verify')[0],'B4_1')
        self.assertEqual(heading('Part E: Output Measurements: To assess')[1],'Output Measurements')


class PreparationWorkflowTests(TestCase):
    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory());self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('prep-admin',password='PrepCheck!598')
        self.user=U.objects.create_user('prep-user',password='PrepCheck!598');self.other=U.objects.create_user('prep-other',password='PrepCheck!598')
        self.data=marked_book();self.client.force_login(self.user)

    def values(self,plan):
        form=PreparationReviewForm(plan=plan)
        return {key:field.initial or '' for key,field in form.fields.items()}|{'confirmed':True}

    def test_upload_review_download_and_owner_isolation(self):
        response=self.client.post(reverse('preparation_upload'),{'workbook':SimpleUploadedFile('Marked.xlsx',self.data)})
        self.assertEqual(response.status_code,302);source=PreparationSource.objects.get()
        values=self.values(source.manifest)
        for i,item in enumerate(source.manifest['fields']):
            if item['cell']=='C2':values.pop(f'include_{i}',None)
        self.assertEqual(self.client.post(reverse('preparation_review',args=[source.pk]),values).status_code,302)
        output=PreparedWorkbook.objects.get();self.assertEqual(output.manifest['plan']['counts']['fields'],3)
        reopened=self.client.get(reverse('preparation_review',args=[source.pk]))
        excluded_index=next(i for i,f in enumerate(source.manifest['fields']) if f['cell']=='C2')
        self.assertFalse(reopened.context['form'][f'include_{excluded_index}'].value())
        response=self.client.get(reverse('prepared_download',args=[output.pk]))
        self.assertEqual(b''.join(response.streaming_content),read_version(output));self.assertEqual(response['Cache-Control'],'private, no-store')
        self.client.force_login(self.other)
        for name,pk in [('preparation_review',source.pk),('prepared_workbook',output.pk),('prepared_download',output.pk)]:
            self.assertEqual(self.client.get(reverse(name,args=[pk])).status_code,403)
        self.assertEqual(self.client.post(reverse('preparation_review',args=[source.pk]),values).status_code,403)
        self.client.force_login(self.admin);self.assertEqual(self.client.get(reverse('prepared_workbook',args=[output.pk])).status_code,200)

    def test_history_is_immutable_bad_files_and_audit_failures_are_atomic(self):
        with self.assertRaises(ValidationError):upload_marked(self.user,b'bad','x.xlsx')
        source=upload_marked(self.user,self.data,'Source.xlsx');files=set(Path(self.storage).rglob('*.xlsx'))
        with patch('qa.preparation_services.audit',side_effect=RuntimeError('audit test')):
            with self.assertRaises(RuntimeError):generate_prepared(self.user,source.pk,self.values(source.manifest))
        self.assertEqual(set(Path(self.storage).rglob('*.xlsx')),files);self.assertFalse(PreparedWorkbook.objects.exists())
        output=generate_prepared(self.user,source.pk,self.values(source.manifest))
        for Model,pk in [(PreparationSource,source.pk),(PreparedWorkbook,output.pk)]:
            with self.assertRaises(DatabaseError),transaction.atomic():Model.objects.filter(pk=pk).update(sha256='forged')
        self.assertTrue(AuditEvent.objects.filter(action='workbook_preparation.generated').exists())

    def test_prepared_catalog_controls_import_and_linac_specific_section_choices(self):
        plan=scan_marked(self.data);prepared,_=build_prepared(self.data,plan)
        site=Site.objects.create(name='Site');site.members.add(self.user)
        machine=Machine.objects.create(site=site,name='Different linac',serial='X1');machine.users.add(self.user)
        golden=mutate_template(self.admin,'add',name='Prepared golden',frequency='monthly',data=prepared,filename='Ready.xlsx',reason='Test')
        master=mutate_template(self.user,'inherit',template_id=golden.pk,revision=1,machine_id=machine.pk,name='Own master',reason='Test')
        groups,_=available_sections(machine);self.assertEqual(len(groups),1)
        record=start_workbook(self.user,machine_id=machine.pk,source_id=latest_version(master).pk,period=date(2026,11,1),run_date=date(2026,11,20),label='Test')
        from .workbook_extraction import extract_saved,catalog_for_workbook
        payload=extract_saved(prepared,catalog_for_workbook(prepared))
        self.assertEqual(len(payload['fields']),4);self.assertEqual(payload['unknown_names'],[])
        self.assertEqual(len(catalog_for_workbook(prepared)['groups']),1)
        self.assertContains(self.client.get(reverse('workbook_trend_choose',args=[machine.pk])),'C1 · Flatness and Symmetry')
        self.assertNotContains(self.client.get(reverse('workbook_trend_choose',args=[machine.pk])),'G · EDW')
    def test_prepared_to_golden_has_metadata_prompt_exact_bytes_and_admin_permission(self):
        source=upload_marked(self.user,self.data,'Source.xlsx')
        output=generate_prepared(self.user,source.pk,self.values(source.manifest))
        url=reverse('prepared_save_golden',args=[output.pk])
        self.assertEqual(self.client.get(url).status_code,403)
        self.assertEqual(self.client.post(url,{'name':'Forbidden','frequency':'monthly','reason':'Test'}).status_code,403)
        self.client.force_login(self.admin);self.assertContains(self.client.get(url),'Save as Golden Template')
        self.assertEqual(self.client.post(url,{'name':'Published','frequency':'monthly','reason':'Reviewed template'}).status_code,302)
        from .models import WorkbookTemplate
        golden=WorkbookTemplate.objects.get(name='Published')
        self.assertIsNone(golden.machine_id);self.assertEqual(read_version(latest_version(golden)),read_version(output))
        self.assertTrue(latest_version(golden).relative_path.startswith('GoldenTemplates/'))
