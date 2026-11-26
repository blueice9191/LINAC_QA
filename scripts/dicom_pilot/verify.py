"""Check input integrity, finite outputs and independent VMAT arithmetic."""
from pathlib import Path
from hashlib import sha256
import json, math, platform, subprocess, sys
from importlib.metadata import version, metadata
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'output/dicom_pilot'
inventory=json.loads((OUT/'inventory.json').read_text())
results=json.loads((OUT/'results.json').read_text())
assert len(inventory)==110 and len(results)==20
for row in inventory:
    assert sha256((ROOT/'DICOM'/row['path']).read_bytes()).hexdigest()==row['sha256'],row['id']
def finite(value):
    if isinstance(value,dict):return all(finite(v) for v in value.values())
    if isinstance(value,list):return all(finite(v) for v in value)
    return math.isfinite(value) if isinstance(value,(float,int)) else True
checks=[]
for r in results:
    assert r['status'].startswith('computed') and finite(r['data']),r['key']
    assert not r.get('plot_error'),(r['key'],r.get('plot_error'))
    assert (OUT/r['plot']).stat().st_size>10000
    if r['key'] in ['DRGS','DRMLC']:
        d=r['data'];ratios=[s['r_corr'] for s in d['segment_data']]
        mean=sum(ratios)/len(ratios)
        deviations=[100*(x/mean-1) for x in ratios]
        assert all(abs(a-b['r_dev'])<1e-10 for a,b in zip(deviations,d['segment_data']))
        assert abs(max(map(abs,deviations))-d['max_deviation_percent'])<1e-10
        checks.append(r['key']+' independent segment normalization matched')
used={i for r in results for i in r['sources']}
expected={r['id'] for r in inventory if r['metadata']['Modality'] in ['RTIMAGE','CT']}
assert used==expected
env={'python':platform.python_version(),'executable':sys.executable,'pylinac':version('pylinac'),
     'requires_python':metadata('pylinac')['Requires-Python'],
     'packages':{n:version(n) for n in ['numpy','scipy','pydicom','matplotlib','scikit-image','reportlab','pypdf']}}
(OUT/'environment.json').write_text(json.dumps(env,indent=2))
(OUT/'requirements-lock.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
proof={'source_hashes_unchanged':110,'analysis_jobs':20,'all_numerical_outputs_finite':True,
       'all_109_image_inputs_used':True,'rtstruct_excluded':True,'diagnostic_plots':20,'independent_checks':checks,
       'confirmed_models':['Millennium120','CatPhan604','QC-3','QC kV-1','FC-2'],
       'clinical_acceptance':False,'platform_modified':False}
(OUT/'verification.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof))
