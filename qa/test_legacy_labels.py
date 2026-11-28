from io import BytesIO
from zipfile import ZipFile
from django.test import SimpleTestCase
from .legacy_labels import normalize_legacy
from .historical_matching import package_data
from .workbook_extraction import NS
from .test_historical_import import fixture


def legacy_book():
    rows='''<row r="1"><c r="A1" t="inlineStr"><is><t>B2: Optical Indicator (ODI)</t></is></c></row>
    <row r="2"><c r="A2" t="inlineStr"><is><t>Mechanical Test (mm):</t></is></c><c r="D2"><v>100</v></c></row>
    <row r="3"><c r="A3" t="inlineStr"><is><t>Optical Distance Location (mm):</t></is></c><c r="D3"><v>100.1</v></c></row>
    <row r="4"><c r="D4" t="str"><f t="shared" si="0" ref="D4:D5">IF(ABS(D3-D2)&lt;=2,"Yes","No")</f><v>Yes</v></c><c r="E4" t="str"><f>IF(1,"Yes","No")</f></c></row>
    <row r="5"><c r="D5" t="str"><f t="shared" si="0"/><v>No</v></c></row>
    <row r="6"><c r="A6" t="inlineStr"><is><t>Result</t></is></c><c r="B6" t="inlineStr"><is><t>No</t></is></c><c r="D6" t="e"><f t="shared" si="0"/><v>#DIV/0!</v></c></row>
    <row r="7"><c r="A7" t="inlineStr"><is><t>Unrelated flag</t></is></c><c r="B7" t="inlineStr"><is><t>No</t></is></c></row>
    <row r="9"><c r="F9" t="str"><f>IF(DATEDIF(D2,D3,"D")&gt;5,"YES!","no")</f><v>no</v></c></row>
    <row r="10"><c r="F10" t="str"><f>IF(B7="Yes","Yes","No")</f><v>No</v></c></row>'''
    sheet='<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+rows+'''</sheetData><conditionalFormatting sqref="D4:D5"><cfRule type="containsText" text="Yes"><formula>NOT(ISERROR(SEARCH("Yes",D4)))</formula></cfRule></conditionalFormatting></worksheet>'''
    out=BytesIO()
    with ZipFile(BytesIO(fixture(sheet='Mechanical'))) as z,ZipFile(out,'w') as saved:
        for info in z.infolist():saved.writestr(info,sheet.encode() if info.filename=='xl/worksheets/sheet1.xml' else z.read(info.filename))
    return out.getvalue()


class LegacyLabelTests(SimpleTestCase):
    def test_cm_outcomes_shared_formulas_and_colors_without_threshold_changes(self):
        source=legacy_book();result,report=normalize_legacy(source);s=package_data(result)[0][0]
        self.assertEqual(s['text']['A2'],'Mechanical Test (cm):');self.assertEqual(s['text']['A3'],'Optical Distance Location (cm):')
        self.assertEqual(s['text']['D4'],'Pass');self.assertEqual(s['text']['D5'],'Fail');self.assertEqual(s['text']['B6'],'Fail')
        self.assertEqual(s['text']['D3'],'100.1');self.assertIn('<=2',s['cells']['D4'].find('s:f',NS).text)
        self.assertIn('"Pass"',s['cells']['D4'].find('s:f',NS).text);self.assertIsNone(s['cells']['D5'].find('s:f',NS).text)
        self.assertEqual(s['text']['E4'],'')
        self.assertEqual(s['text']['D6'],'#DIV/0!');self.assertEqual(s['cells']['D6'].get('t'),'e')
        with ZipFile(BytesIO(result)) as z:self.assertIn(b'SEARCH("Pass",D4)',z.read('xl/worksheets/sheet1.xml'))
        self.assertGreater(report['format_tokens'],0)

    def test_configuration_flags_and_input_comparisons_preserved(self):
        result,_=normalize_legacy(legacy_book());s=package_data(result)[0][0]
        self.assertEqual(s['text']['B7'],'No');self.assertEqual(s['text']['F9'],'no');self.assertEqual(s['text']['F10'],'No')
        self.assertIn('"YES!"',s['cells']['F9'].find('s:f',NS).text)
        self.assertIn('B7="Yes"',s['cells']['F10'].find('s:f',NS).text)

    def test_idempotent_and_unrelated_native_parts_preserved(self):
        source=legacy_book();result,report=normalize_legacy(source);again,second=normalize_legacy(result)
        self.assertEqual(again,result);self.assertEqual(second['cells'],[])
        with ZipFile(BytesIO(source)) as before,ZipFile(BytesIO(result)) as after:
            for name in before.namelist():
                if name!='xl/worksheets/sheet1.xml':self.assertEqual(before.read(name),after.read(name))
