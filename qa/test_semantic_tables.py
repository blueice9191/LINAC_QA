from django.test import SimpleTestCase
from .test_outcome_matching import sheet
from .semantic_tables import describe,match_cell,beam

def row(n,values):
    cells=[]
    for col,value in values.items():
        if isinstance(value,(int,float)):cells.append(f'<c r="{col}{n}"><v>{value}</v></c>')
        else:cells.append(f'<c r="{col}{n}" t="inlineStr"><is><t>{value}</t></is></c>')
    return f'<row r="{n}">'+''.join(cells)+'</row>'

def match(ref,a,b):return match_cell(ref,a,b,describe(a),describe(b))

class SemanticTableTests(SimpleTestCase):
    def test_reordered_baseline_current_difference_and_moved_columns(self):
        a=sheet(row(1,{'A':'D1. Flatness'})+row(2,{'B':'X Flatness (%)','C':'X Symmetry (%)'})+row(3,{'A':'6MeV','B':1,'C':2})+row(5,{'A':'Baseline Flatness'})+row(6,{'B':'X Flatness (%)','C':'X Symmetry (%)'})+row(7,{'A':'6MeV','B':3,'C':4})+row(9,{'A':'Difference:'})+row(10,{'B':'X Flatness (%)','C':'X Symmetry (%)','D':'Pass'})+row(11,{'A':'6MeV','B':5,'C':6,'D':'Pass'}))
        b=sheet(row(20,{'B':'Baseline Flatness'})+row(22,{'D':'X Flatness (%)','E':'X Symmetry (%)'})+row(23,{'B':'6 MeV','D':999,'E':999})+row(40,{'B':'Monthly measurements'})+row(42,{'D':'X Flatness (%)','E':'X Symmetry (%)'})+row(43,{'B':'6 MeV','D':888,'E':888})+row(60,{'B':'Difference:'})+row(62,{'D':'X Flatness (%)','E':'X Symmetry (%)','F':'Pass'})+row(63,{'B':'6 MeV','D':777,'E':777,'F':'No'}))
        self.assertEqual(match('B3',a,b)[1],'D43');self.assertEqual(match('B7',a,b)[1],'D23');self.assertEqual(match('D11',a,b)[1],'F63')

    def test_output_uses_energy_not_row_order_and_preserves_beam_family(self):
        a=sheet(row(1,{'A':'Monthly QA: Photons'})+row(2,{'A':'Energy','B':'Monthly output','C':'PASS(2%,Y/N)'})+row(3,{'A':'6X','B':1,'C':'Pass'})+row(4,{'A':'6FFF','B':1,'C':'Pass'}))
        b=sheet(row(10,{'D':'Solid Water Baseline'})+row(12,{'D':'Energy','F':'Monthly output','G':'Pass'})+row(13,{'D':'6MV','F':0,'G':'No'})+row(20,{'D':'Monthly QA: Electrons'})+row(22,{'D':'Energy','F':'Monthly output','G':'Pass'})+row(23,{'D':'6MeV','F':0,'G':'No'})+row(40,{'D':'Monthly QA: Photons'})+row(42,{'D':'Energy','F':'Monthly output','G':'Pass'})+row(43,{'D':'6 MV FFF','F':0,'G':'No'})+row(45,{'D':'6 MV','F':0,'G':'No'}))
        self.assertEqual(match('B3',a,b)[1],'F45');self.assertEqual(match('B4',a,b)[1],'F43')
        self.assertEqual(beam('6x (d=1.50cm)'),beam('6MV (d=1.5 cm)'))
        self.assertNotEqual(beam('6x (d=1.5cm)'),beam('6x (d=15cm)'))
        self.assertNotEqual(beam('6MV'),beam('6MeV'));self.assertNotEqual(beam('6MV'),beam('6FFF'))

    def test_edw_numeric_energy_wedge_and_angle_are_composite_identifiers(self):
        a=sheet(row(1,{'A':'Detail measurement'})+row(2,{'A':'Wedge Angle (Y1)','B':'Energy [MV]','C':'Collimator Angle','D':'Meas / Std','E':'Pass?'})+row(3,{'A':'60 EDW (15x15)','B':6,'C':'90˚','D':1,'E':'Pass'}))
        b=sheet(row(20,{'D':'Detail measurement'})+row(22,{'D':'Wedge Angle (Y1)','E':'Energy [MV]','F':'Collimator Angle','G':'Meas / Std','H':'Sat?'})+row(23,{'D':'60 EDW (15x15)','E':10,'F':'90deg','G':999,'H':'Yes'})+row(24,{'D':'30 EDW (15x15)','E':6,'F':'90deg','G':999,'H':'Yes'})+row(25,{'D':'60 EDW (15x15)','E':6,'F':'0deg','G':999,'H':'Yes'})+row(26,{'D':'60 EDW (15x15)','E':6,'F':'90deg','G':999,'H':'Yes'}))
        self.assertEqual(match('D3',a,b)[1],'G26');self.assertEqual(match('E3',a,b)[1],'H26')

    def test_duplicate_tables_and_missing_cells_stay_unresolved(self):
        a=sheet(row(2,{'A':'Energy','B':'Monthly output','C':'Pass'})+row(3,{'A':'6X','B':1,'C':'Pass'}))
        b=sheet(row(12,{'A':'Energy','B':'Monthly output','C':'Pass'})+row(13,{'A':'6MV','B':1,'C':'Yes'})+row(22,{'A':'Energy','B':'Monthly output','C':'Pass'})+row(23,{'A':'6MV','B':1,'C':'Yes'}))
        supported,ref,reason=match('B3',a,b);self.assertTrue(supported);self.assertIsNone(ref);self.assertIn('ambiguous',reason)
        missing=sheet(row(12,{'A':'Energy','B':'Monthly output','C':'Pass'})+row(13,{'A':'6MV','C':'Yes'}))
        self.assertIsNone(match('B3',a,missing)[1])

    def test_pdd_shift_outcome_does_not_match_ratio_difference_method(self):
        a=sheet(row(2,{'A':'Energy','B':'Monthly PDD Ratio','C':'PDD Shift (mm)','D':'Pass'})+row(3,{'A':'6MeV','B':1,'C':0,'D':'Pass'}))
        b=sheet(row(12,{'A':'Energy','B':'Monthly PDD Ratio','C':'PDD ratio Diff (%)','D':'Pass'})+row(13,{'A':'6MeV','B':1,'C':0,'D':'Yes'}))
        self.assertIsNone(match('D3',a,b)[1])
