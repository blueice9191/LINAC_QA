from io import BytesIO
from zipfile import ZipFile
from django.test import SimpleTestCase
from .test_historical_import import fixture
from .historical_imports import matching_material
from .historical_matching import package_data,prepare_import

def remove_heading(data):
    out=BytesIO()
    with ZipFile(BytesIO(data)) as z,ZipFile(out,'w') as saved:
        for info in z.infolist():
            raw=z.read(info.filename)
            if info.filename.endswith('sheet1.xml'):raw=raw.replace(b'E. Output Measurements',b'')
            saved.writestr(info,raw)
    return out.getvalue()

class MissingLabelTests(SimpleTestCase):
    def test_missing_label_is_copied_and_named_without_touching_existing_sheets(self):
        source=remove_heading(fixture());template=fixture(named=True)
        labeled,plan=matching_material(template,source)
        self.assertEqual(plan['label_insertions']['added'],1)
        item=plan['label_insertions']['labels'][0]
        self.assertEqual(item['text'],'E. Output Measurements');self.assertEqual(item['sheet'],'QA Section Labels')
        with ZipFile(BytesIO(source)) as before,ZipFile(BytesIO(labeled)) as after:
            for part in before.namelist():
                if part not in ['xl/workbook.xml','xl/_rels/workbook.xml.rels','[Content_Types].xml']:self.assertEqual(before.read(part),after.read(part))
        named,_=prepare_import(labeled,dict(plan,source_sha256=plan['matching_source_sha256']),{f['name']:f['binding'] for f in plan['fields']})
        sheets,_,bindings,_=package_data(named)
        self.assertEqual(bindings[item['name']],('QA Section Labels','B2'))
        self.assertEqual(next(s for s in sheets if s['name']=='QA Section Labels')['text']['B2'],item['text'])

    def test_deterministic_and_reuses_existing_inserted_labels(self):
        source=remove_heading(fixture());template=fixture(named=True)
        first,p=matching_material(template,source);second,q=matching_material(template,source)
        self.assertEqual(first,second);self.assertEqual(p['review_token'],q['review_token'])
        reused,r=matching_material(template,first)
        self.assertEqual(reused,first);self.assertEqual(r['label_insertions']['added'],0)
        self.assertTrue(r['label_insertions']['labels'][0]['reused'])

    def test_existing_or_ambiguous_headings_are_not_copied_or_overwritten(self):
        source=fixture();same,p=matching_material(fixture(named=True),source)
        self.assertEqual(same,source);self.assertEqual(p['label_insertions']['added'],0)
        out=BytesIO()
        with ZipFile(BytesIO(source)) as z,ZipFile(out,'w') as saved:
            for info in z.infolist():
                raw=z.read(info.filename)
                if info.filename.endswith('sheet1.xml'):raw=raw.replace(b'</sheetData>',b'<row r="12"><c r="A12" t="inlineStr"><is><t>E. Output Measurements</t></is></c></row></sheetData>')
                saved.writestr(info,raw)
        ambiguous=out.getvalue();result,q=matching_material(fixture(named=True),ambiguous)
        self.assertEqual(result,ambiguous);self.assertEqual(q['label_insertions']['added'],0)
        self.assertFalse(next(f for f in q['fields'] if f['name'].endswith('_Label'))['binding'])

    def test_existing_named_blank_heading_is_filled_without_reassigning_its_name(self):
        template=fixture(named=True);source=remove_heading(template)
        result,p=matching_material(template,source)
        self.assertEqual(p['label_insertions']['added'],1);self.assertTrue(p['label_insertions']['labels'][0]['existing_blank'])
        sheets,_,before,_=package_data(source);after,_,bindings,_=package_data(result)
        self.assertEqual(before,bindings);self.assertEqual(len(after),len(sheets))
        self.assertEqual(after[0]['text']['A1'],'E. Output Measurements')
        again,q=matching_material(template,result);self.assertEqual(again,result);self.assertEqual(q['label_insertions']['added'],0)

    def test_label_tab_name_collision_keeps_existing_tab_intact(self):
        first,p=matching_material(fixture(named=True),remove_heading(fixture()));out=BytesIO()
        with ZipFile(BytesIO(first)) as z,ZipFile(out,'w') as target:
            for info in z.infolist():
                raw=z.read(info.filename)
                if info.filename.startswith('xl/worksheets/qaLabels'):raw=raw.replace(b'Copied template section label',b'Unrelated user table')
                target.writestr(info,raw)
        source=out.getvalue();result,q=matching_material(fixture(named=True),source)
        self.assertEqual(q['label_insertions']['labels'][0]['sheet'],'QA Section Labels 2')
        with ZipFile(BytesIO(source)) as old,ZipFile(BytesIO(result)) as new:self.assertEqual(old.read('xl/worksheets/qaLabels1.xml'),new.read('xl/worksheets/qaLabels1.xml'))
