from io import BytesIO
from zipfile import ZipFile
from django.test import SimpleTestCase
from .historical_matching import package_data,linked_outcome,formula_at,local_dependencies
from .test_historical_import import fixture

def sheet(xml):
    out=BytesIO()
    with ZipFile(BytesIO(fixture())) as z,ZipFile(out,'w') as target:
        for info in z.infolist():
            target.writestr(info,('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+xml+'</sheetData></worksheet>').encode() if info.filename.endswith('sheet1.xml') else z.read(info.filename))
    return package_data(out.getvalue())[0][0]

def title(row=1,text='B1. Lasers'):
    return f'<row r="{row}"><c r="A{row}" t="inlineStr"><is><t>{text}</t></is></c></row>'

class OutcomeMatchingTests(SimpleTestCase):
    def test_shifted_result_follows_matched_measurement_not_result_word(self):
        template=sheet(title()+'''<row r="3"><c r="B3"><v>0.1</v></c></row><row r="4"><c r="B4" t="str"><f>IF(ABS(B3)&lt;=2,"Pass","Fail")</f><v>Pass</v></c></row>''')
        old=sheet(title(6)+'''<row r="8"><c r="D8"><v>0.1</v></c></row><row r="9"><c r="D9" t="str"><f>IF(D8&lt;=2,"Yes","No")</f><v>Yes</v></c></row>''')
        field={'name':'QA_Monthly_B1_0002','template_cell':'B4'}
        values=[{'role':'numeric measurement','template_sheet':'Output','template_cell':'B3','binding':"'Output'!$D$8"}]
        self.assertEqual(linked_outcome(field,template,old,{'QA_Monthly_B1_Label':('Output','A1')},values)[0],'D9')

    def test_ambiguous_or_other_section_or_unmatched_dependency_not_guessed(self):
        template=sheet(title()+'''<row r="3"><c r="B3"><v>1</v></c></row><row r="4"><c r="B4"><f>IF(B3&lt;2,"Pass","Fail")</f></c></row>'''+title(10,'B2. ODI'))
        old=sheet(title()+'''<row r="3"><c r="B3"><v>1</v></c></row><row r="4"><c r="B4"><f>IF(B3&lt;2,"Yes","No")</f></c></row><row r="5"><c r="B5"><f>IF(B3&lt;1,"Yes","No")</f></c></row>'''+title(10,'B2. ODI'))
        bindings={'QA_Monthly_B1_Label':('Output','A1'),'QA_Monthly_B2_Label':('Output','A10')};field={'name':'QA_Monthly_B1_0002','template_cell':'B4'}
        values=[{'role':'numeric measurement','template_sheet':'Output','template_cell':'B3','binding':"'Output'!$B$3"}]
        self.assertIsNone(linked_outcome(field,template,old,bindings,values)[0])
        self.assertIsNone(linked_outcome(field,template,old,bindings,[])[0])
        outside=sheet(title()+title(10,'B2. ODI')+'''<row r="11"><c r="B11"><f>IF(B3&lt;2,"Yes","No")</f></c></row>''')
        self.assertIsNone(linked_outcome(field,template,outside,bindings,values)[0])

    def test_shared_formula_translation_respects_absolute_refs_and_strings(self):
        s=sheet('''<row r="4"><c r="B4"><f t="shared" si="1" ref="B4:C4">IF(AND(B3&lt;=$A$1,B$2&gt;0,$A3&gt;0),"B3 Yes","No")</f></c><c r="C4"><f t="shared" si="1"/></c></row>''')
        expanded=formula_at(s,'C4');self.assertIn('C3<=',expanded);self.assertIn('$A$1',expanded);self.assertIn('C$2',expanded);self.assertIn('$A3',expanded);self.assertIn('"B3 Yes"',expanded)
        self.assertEqual(local_dependencies(expanded),{'C3','A1','C2','A3'})
        self.assertEqual(local_dependencies("IF('Other'!A1,\"Yes\",\"No\")"),set())
