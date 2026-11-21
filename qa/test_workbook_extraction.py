from copy import deepcopy
from io import BytesIO
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import DatabaseError,transaction
from django.test import TestCase,SimpleTestCase
from .workbook_extraction import extract_saved,number_display
from .workbook_services import mutate_template,latest_version
from datetime import date


def sample_catalog():
    def field(name,role='numeric measurement',metric='metric'):
        return {'excel_name':name,'role':role,'metric_id':metric}
    return {'shared_worksheet_context':[field('QA_Monthly_META_0001','supporting context','measurement_date')],
        'groups':[{'members':[field('QA_Monthly_D1_0001'),field('QA_Monthly_D1_0002','recorded outcome')]}]}


def named_workbook(ref="'Sheet 1'!$A$1",value='<c r="A1" s="1"><f>1/2</f><v>0.5</v></c>',extra='',date1904=False):
    out=BytesIO()
    with ZipFile(out,'w') as z:
        z.writestr('[Content_Types].xml','<Types/>');z.writestr('_rels/.rels','<Relationships/>')
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships><Relationship Id="s1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr('xl/workbook.xml',f'''<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><workbookPr date1904="{int(date1904)}"/><sheets><sheet name="Sheet 1" sheetId="1" r:id="s1"/></sheets><definedNames><definedName name="QA_Monthly_D1_0001">{ref}</definedName><definedName name="QA_Monthly_D1_0002">'Sheet 1'!$B$1</definedName><definedName name="QA_Monthly_META_0001">'Sheet 1'!$C$1</definedName>{extra}</definedNames></workbook>''')
        z.writestr('xl/styles.xml','<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="10"/></cellXfs></styleSheet>')
        z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1">{value}<c r="B1" t="inlineStr"><is><t>Yes</t></is></c><c r="C1"><v>1</v></c></row></sheetData></worksheet>')
    return out.getvalue()


class SavedValueReaderTests(SimpleTestCase):
    def read(self,**kwargs):return extract_saved(named_workbook(**kwargs),sample_catalog())

    def test_machine_serial_does_not_match_a_longer_serial_by_substring(self):
        from .workbook_import_services import identity_matches
        self.assertFalse(identity_matches('123','SN1234'))
        self.assertTrue(identity_matches('5717','TrueBeam SN5717'))
        self.assertTrue(identity_matches('C-123','SN C-123'))

    def test_raw_ratio_display_status_and_date_are_distinct(self):
        fields=self.read()['fields'];self.assertEqual(fields['QA_Monthly_D1_0001']['value'],0.5)
        self.assertEqual(fields['QA_Monthly_D1_0001']['display'],'50.00%')
        self.assertEqual(fields['QA_Monthly_D1_0002']['value'],'Yes')
        self.assertEqual(fields['QA_Monthly_META_0001']['value'],'1900-01-01')
        self.assertEqual(self.read(date1904=True)['fields']['QA_Monthly_META_0001']['value'],'1904-01-02')

    def test_zero_blank_error_and_missing_formula_cache_are_not_interchanged(self):
        for cell,state,value in [('<c r="A1"><v>0</v></c>','ok',0),('<c r="A1"/>','blank',None),
            ('<c r="A1"><f>1/0</f></c>','missing_cache',None),('<c r="A1" t="e"><v>#DIV/0!</v></c>','excel_error',None),
            ('<c r="A1" t="str"><v>abc</v></c>','type_mismatch',None),('<c r="A1"><v>NaN</v></c>','invalid_value',None)]:
            result=self.read(value=cell)['fields']['QA_Monthly_D1_0001'];self.assertEqual(result['state'],state);self.assertEqual(result['value'],value)

    def test_names_follow_current_reference_and_bad_or_duplicate_names_are_flagged(self):
        moved=self.read(ref="'Sheet 1'!$D$4",value='<c r="D4"><v>-2.5</v></c>')['fields']['QA_Monthly_D1_0001']
        self.assertEqual(moved['value'],-2.5);self.assertEqual(moved['source']['cell'],'D4')
        for ref in ['#REF!',"'Sheet 1'!$A$1:$B$1","'[Other.xlsx]Sheet 1'!$A$1", "'Sheet 1'!$XFE$1"]:
            self.assertEqual(self.read(ref=ref)['fields']['QA_Monthly_D1_0001']['state'],'invalid_reference')
        duplicate='<definedName name="qa_monthly_d1_0001" localSheetId="0">\'Sheet 1\'!$A$1</definedName>'
        self.assertEqual(self.read(extra=duplicate)['fields']['QA_Monthly_D1_0001']['state'],'conflicting_name')
        unknown='<definedName name="QA_Monthly_D1_9999">\'Sheet 1\'!$A$1</definedName>'
        self.assertEqual(self.read(extra=unknown)['unknown_names'],['QA_Monthly_D1_9999'])

    def test_missing_name_and_catalog_duplicates_and_rounding(self):
        catalog=sample_catalog();catalog['groups'][0]['members'].append({'excel_name':'Absent','role':'numeric measurement'})
        self.assertEqual(extract_saved(named_workbook(),catalog)['fields']['Absent']['state'],'missing_name')
        catalog['groups'][0]['members'].append(deepcopy(catalog['groups'][0]['members'][0]))
        with self.assertRaises(ValidationError):extract_saved(named_workbook(),catalog)
        from decimal import Decimal
        self.assertEqual(number_display(Decimal('0.66192235479377382'),'0.0%'),'66.2%')
        self.assertEqual(number_display(Decimal('-1.005'),'0.00'),'-1.01')
