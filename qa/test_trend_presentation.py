from copy import deepcopy
from django.test import SimpleTestCase
from .workbook_report_services import chart_for,present_report


class TrendPresentationTests(SimpleTestCase):
    def payload(self,metric='normalized_output',values=(.98,1.02)):
        runs=[{'id':i+1,'period':'2026-11-01','label':f'Run {i+1}'} for i in range(len(values))]
        series=[]
        for energy in ['photon.6mv','photon.10mv']:
            series.append({'metric':metric,'role':'numeric measurement','unit':'ratio' if metric!='pdd_shift' else 'mm','method':'reviewed','dimensions':{'energy_id':energy},'name':'stable-name-'+energy,'label':'Measurement','points':{str(i+1):{'state':'ok' if v is not None else 'missing_name','value':v,'display':str(v)} for i,v in enumerate(values)}})
        return {'runs':runs,'groups':[{'id':'test','label':'Test','series':series,'contexts':{}}]}

    def test_output_reference_precision_and_narrow_ranges(self):
        for values in [(1.04,1.06),(.91,.95),(1.,1.),(1.000001,1.000002)]:
            p=self.payload(values=values);chart=chart_for(p['groups'][0]['series'],p['runs'])
            labels=[t['label'] for t in chart['yticks']]
            table=present_report(p)[0]['compact_tables'][0]
            self.assertEqual(table['rows'][0]['cells'][0]['display'],f'{values[0]:.3f}')
            self.assertIn('1.00',labels);self.assertEqual(len(labels),len(set(labels)))
            self.assertTrue(all(len(label.split('.')[1])==2 for label in labels))
            for line in chart['lines']:
                self.assertTrue(all(22<=dot['y']<=218 for dot in line['dots']))

    def test_pdd_percent_and_offset_axis(self):
        p=self.payload('monthly_pdd_ratio',(.66359,.66442));chart=chart_for(p['groups'][0]['series'],p['runs'])
        self.assertEqual(chart['unit'],'%');self.assertTrue(all(t['label'].endswith('%') and len(t['label'].split('.')[1])==2 for t in chart['yticks']))
        p=self.payload('pdd_shift',(-.29123,-.28456));chart=chart_for(p['groups'][0]['series'],p['runs'])
        self.assertEqual(chart['unit'],'mm');self.assertTrue(all(len(t['label'].split('.')[1])==2 for t in chart['yticks']))

    def test_compact_tables_repeats_missing_and_frozen_values(self):
        payload=self.payload('monthly_pdd_ratio',(.66359,None));original=deepcopy(payload)
        table=present_report(payload)[0]['compact_tables'][0]
        self.assertEqual(table['energies'],['photon.6mv','photon.10mv'])
        self.assertEqual([r['month'] for r in table['rows']],['11_2026','11_2026'])
        self.assertEqual(table['rows'][0]['cells'][0]['display'],'66.4%')
        self.assertEqual(table['rows'][1]['cells'][0]['state'],'missing_name')
        self.assertEqual(payload,original)

    def test_distinct_methods_are_not_collapsed(self):
        payload=self.payload();extra=deepcopy(payload['groups'][0]['series'][0]);extra['method']='other';payload['groups'][0]['series'].append(extra)
        self.assertEqual(len(present_report(payload)[0]['compact_tables']),2)
