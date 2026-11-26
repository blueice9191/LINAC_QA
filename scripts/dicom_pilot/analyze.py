"""Read-only, standalone PyLinac feasibility run. Not a clinical acceptance tool."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
os.environ['MPLCONFIGDIR'] = str(ROOT / '.runtime/dicom-mpl')
import json
import traceback
import warnings
import argparse
import inspect
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pylinac
from pylinac.picketfence import MLC
from pylinac.planar_imaging import StandardImagingFC2

OUT = ROOT / 'output/dicom_pilot'
ROWS = json.loads((OUT / 'inventory.json').read_text())
FILES = {r['id']: ROOT / 'DICOM' / r['path'] for r in ROWS}
RESULTS = []
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--mlc', choices=['millennium', 'hd'], default='millennium',
                    help='Explicit geometry, never selected by lowest measured error.')
args = parser.parse_args()
selected_mlc = MLC.MILLENNIUM if args.mlc == 'millennium' else MLC.HD_MILLENNIUM

def run(key, ids, factory, parameters, note=''):
    entry = dict(key=key, sources=ids, parameters=parameters, note=note)
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always')
        try:
            obj = factory()
            entry['effective_parameters'] = {
                k: str(v.default) for k, v in inspect.signature(obj.analyze).parameters.items()
                if v.default is not inspect.Parameter.empty
            } | parameters
            obj.analyze(**parameters)
            entry['data'] = json.loads(obj.results_data(as_json=True))
            entry['text'] = obj.results()
            entry['status'] = 'computed - review required'
            try:
                plotted = obj.plot_analyzed_image(show=False)
                fig = plotted[0][0] if isinstance(plotted, tuple) and plotted[0] else plt.gcf()
                fig.set_size_inches(12, 7 if key.startswith('CBCT') else 5.5)
                fig.savefig(OUT / (key + '.png'), dpi=160, bbox_inches='tight')
                entry['plot'] = key + '.png'
                if key.startswith('CBCT'):
                    for component in ['hu', 'un', 'sp', 'lc']:
                        obj.plot_analyzed_subimage(component, show=False)
                        plt.gcf().savefig(OUT / (key + '_' + component + '.png'), dpi=160, bbox_inches='tight')
            except Exception as exc:
                entry['plot_error'] = str(exc)
            print(key, 'COMPUTED', flush=True)
        except Exception as exc:
            entry.update(status='not computed', error=type(exc).__name__ + ': ' + str(exc))
            (OUT / (key + '_error.txt')).write_text(traceback.format_exc())
            print(key, entry['error'], flush=True)
        entry['warnings'] = list(dict.fromkeys(str(w.message) for w in captured))
    plt.close('all')
    RESULTS.append(entry)
    (OUT / 'results.json').write_text(json.dumps(RESULTS, indent=2, default=str))

for key, source in [('PF_G0','IMG010'), ('PF_G90','IMG003'), ('PF_G180','IMG002'), ('PF_G270','IMG004'), ('PF_RA','IMG101')]:
    run(key,[source],lambda s=source:pylinac.PicketFence(str(FILES[s]),mlc=selected_mlc),
        dict(tolerance=.5,action_tolerance=.25),
        f'{args.mlc} geometry; user confirmed Millennium120 for this sample. 39 cm static field supports that identity. Legacy script thresholds. Combined leaf-pair errors. RA is one integrated image, not proof of arc coverage.')
for key, cls, ids in [('DRGS',pylinac.DRGS,['IMG005','IMG006']),('DRMLC',pylinac.DRMLC,['IMG008','IMG007'])]:
    run(key,ids,lambda c=cls,ii=ids:c(image_paths=tuple(str(FILES[i]) for i in ii)),
        dict(segment_size_mm=(5,150),tolerance=2), 'Parameters from user reference scripts; site acceptance not established.')
for source, cls in [('IMG102',pylinac.StandardImagingQCkV),('IMG103',pylinac.StandardImagingQCkV),('IMG104',pylinac.StandardImagingQC3)]:
    run('IQ_'+source,[source],lambda c=cls,s=source:c(str(FILES[s])),{},
        'User confirmed QC kV-1 / QC-3 models; visible pattern agrees; library default contrast/detection settings, not clinical acceptance.')
for source, fff in [('IMG001',False),('IMG009',False),('IMG011',True)]:
    run('Field_'+source,[source],lambda s=source:pylinac.FieldAnalysis(str(FILES[s])),dict(is_FFF=fff),
        'VARIAN protocol; beam-center profiles, central 80%; EPID intensity profile, not water-tank dose validation. FFF flatness is descriptive only.')
for number in range(105,111):
    source=f'IMG{number:03}'
    run('LightRad_'+source,[source],lambda s=source:StandardImagingFC2(str(FILES[s])),{},
        'User confirmed FC-2 four-BB geometry. Radiation-to-BB reference offsets; assumes BBs registered to light field at acquisition.')
ct_ids=[r['id'] for r in ROWS if r.get('metadata',{}).get('Modality')=='CT']
run('CBCT_CatPhan604',ct_ids,lambda:pylinac.CatPhan604([str(FILES[i]) for i in ct_ids]),{},
    'User confirmed CatPhan604 model; module/insert overlays agree. Default tolerances are algorithm configuration only.')
