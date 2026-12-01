"""Isolated PyLinac worker: curated classifiers, explicit uncertainty, dynamic PDF.

No Django or patient identifiers are needed here. Never modifies source images.
"""
import hashlib, inspect, json, math, os, re, time, warnings
from pathlib import Path
from .dicom_options import PLANAR_CLASSES,CHOICES,PF_MLC_ENUMS

def picket_mlc(key):
    from pylinac.picketfence import MLC
    if key not in PF_MLC_ENUMS:raise ValueError('Unsupported MLC geometry; select an implemented model.')
    return MLC[PF_MLC_ENUMS[key]]

def classify(meta):
    label=str(meta.get('RTImageLabel','') or meta.get('SeriesDescription','')).upper()
    if re.search(r'DRGS',label):return 'drgs'
    if re.search(r'DRMLC|VMAT.*(?:\bST\b|_ST)',label):return 'drmlc'
    if re.search(r'PICKET|(?:^|[_ -])PF(?:[_ -]|$)|MLC.*[_ -]G(?:0|90|180|270)',label):return 'pf'
    if re.search(r'^FS[-_]|FLATNESS|SYMMETRY',label):return 'field'
    if re.search(r'LIGHT|RAD.*LIGHT|(?:10|15)\s*[Xx]\s*(?:10|15).*(?:JAW|MLC)',label):return 'light'
    if re.search(r'^KV[-_]|KV.*(?:QC|IQ)|QC.*KV',label):return 'kv'
    if re.search(r'^MV[-_]|MV.*(?:QC|IQ)|QC.*MV',label):return 'mv'
    return 'unclassified'

def atomic_json(path,value):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf-8');tmp.replace(path)

def finite(value):
    if isinstance(value,dict):return all(finite(v) for v in value.values())
    if isinstance(value,list):return all(finite(v) for v in value)
    return math.isfinite(value) if isinstance(value,(int,float)) else True

def process(config,progress=lambda text:None):
    import pydicom, pylinac
    from pylinac import planar_imaging
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    started=time.monotonic();root=Path(config['source']).resolve();out=Path(config['artifacts'])
    out.mkdir(exist_ok=True)
    rows=[];total=0;seen=0
    for parent,dirs,files in os.walk(root,followlinks=False):
        if Path(parent).is_symlink() or Path(parent).is_junction():raise ValueError('Linked input directories are not supported.')
        for name in dirs:
            path=Path(parent)/name
            if path.is_symlink() or path.is_junction():raise ValueError('Linked input directories are not supported.')
        for name in sorted(files):
            seen+=1
            if seen>5000:raise ValueError('Folder contains more than 5,000 files; choose a smaller image folder.')
            path=Path(parent)/name
            if path.is_symlink() or path.is_junction() or not path.resolve().is_relative_to(root):raise ValueError('Linked input files are not supported.')
            size=path.stat().st_size
            if size>128*1024*1024:raise ValueError('An input exceeds 128 MB; select a supported image export.')
            total+=size
            if total>5*1024**3:raise ValueError('Folder exceeds the 5 GB pilot limit.')
            try:ds=pydicom.dcmread(path,stop_before_pixels=True)
            except (pydicom.errors.InvalidDicomError,EOFError):continue
            if str(ds.get('Modality','')) not in ['RTIMAGE','CT','DX','CR']:continue
            # Never serialize PatientName/ID or arbitrary image descriptions.
            safe={k:str(ds.get(k,'')) for k in ['Modality','RTImageLabel','SeriesDescription','SeriesInstanceUID','AcquisitionDate','GantryAngle','RTImageDescription','Rows','Columns','ImagePlanePixelSpacing','RTImageSID','RadiationMachineSAD']}
            row={'id':f'IMG{len(rows)+1:04}','path':str(path.relative_to(root)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'metadata':safe,'size':size}
            row['kind']='ct' if safe['Modality']=='CT' else classify(safe)
            rows.append(row)
    if not rows:raise ValueError('No supported DICOM images found in this folder or its subfolders.')
    options=config['options'];results=[];groups={}
    def run(title,items,cls,params=None):
        progress('Analyzing '+title);r={'test':title,'sources':[x['id'] for x in items],'state':'computed','warnings':[]}
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:
                obj=cls();r['parameters']={k:str(v.default) for k,v in inspect.signature(obj.analyze).parameters.items() if v.default is not inspect.Parameter.empty}|(params or {})
                obj.analyze(**(params or {}));r['data']=json.loads(obj.results_data(as_json=True))
                if not finite(r['data']):raise ValueError('Analysis returned non-finite metrics; review source images.')
                plotted=obj.plot_analyzed_image(show=False)
                fig=plotted[0][0] if isinstance(plotted,tuple) and plotted[0] else plt.gcf()
                for ax in fig.axes:
                    if '.dcm' in ax.get_title().lower():ax.set_title('Source '+', '.join(r['sources']))
                fig.set_size_inches(12,7 if title.startswith('CBCT') else 5.5)
                r['plot']=f'analysis_{len(results)+1:03}.png';fig.savefig(out/r['plot'],dpi=150,bbox_inches='tight')
            except Exception as exc:
                r['state']='analysis error';r['error']=type(exc).__name__+': '+str(exc)[:500];r.pop('data',None)
            r['warnings']=list(dict.fromkeys(str(w.message) for w in caught))
        plt.close('all');results.append(r)
    for row in rows:
        path=root/row['path'];kind=row['kind'];m=row['metadata'];label=m['RTImageLabel'] or row['id']
        if kind in ['ct','drgs','drmlc']:
            # Multiple ambiguous pairs are never chosen by filesystem order.
            key=(kind,m['SeriesInstanceUID']) if kind=='ct' else (kind,str(path.parent),m['AcquisitionDate'],m['RTImageDescription'].splitlines()[0] if m['RTImageDescription'] else '')
            groups.setdefault(key,[]).append(row);continue
        if kind=='pf':
            mlc=picket_mlc(options['mlc'])
            run('Picket fence - '+label,[row],lambda p=path,mlc=mlc:pylinac.PicketFence(str(p),mlc=mlc),dict(tolerance=.5,action_tolerance=.25))
        elif kind in ['mv','kv']:
            klass=getattr(planar_imaging,PLANAR_CLASSES[options[kind]])
            run(kind.upper()+' image quality - '+label,[row],lambda c=klass,p=path:c(str(p)))
        elif kind=='field':run('Field flatness/symmetry - '+label,[row],lambda p=path:pylinac.FieldAnalysis(str(p)),dict(is_FFF='FFF' in m['RTImageDescription'].upper()))
        elif kind=='light':
            if options['light']=='other':results.append(dict(test='Light/radiation - '+label,sources=[row['id']],state='not supported',warnings=['Other phantom selected; no analysis implemented.']))
            else:run('Light/radiation - '+label,[row],lambda p=path:planar_imaging.StandardImagingFC2(str(p)))
    for key,items in groups.items():
        paths=[str(root/x['path']) for x in items];kind=key[0]
        if kind=='ct':
            cls=pylinac.CatPhan604 if options['cbct']=='604' else pylinac.CatPhan504
            run('CBCT CatPhan '+options['cbct']+' - series '+str(len([r for r in results if r['test'].startswith('CBCT')])+1),items,lambda c=cls,pp=paths:c(pp))
        elif len(items)==2:
            cls=pylinac.DRGS if kind=='drgs' else pylinac.DRMLC
            run(kind.upper(),items,lambda c=cls,pp=paths:c(image_paths=pp),dict(tolerance=2,segment_size_mm=(5,150)))
        else:results.append(dict(test=kind.upper(),sources=[x['id'] for x in items],state='ambiguous inputs',warnings=[f'Expected one open and one modulated image, found {len(items)}; select the test-specific folder.']))
    progress('Verifying source hashes')
    for row in rows:
        if hashlib.sha256((root/row['path']).read_bytes()).hexdigest()!=row['sha256']:raise ValueError('A source image changed during analysis. No report released; retry after acquisition finishes.')
    present={r['kind'] for r in rows}
    for kind in ['pf','mv','kv','light','ct','field','drgs','drmlc']:
        if kind not in present:results.append(dict(test=kind.upper(),sources=[],state='not found',warnings=['No confidently labeled inputs found. This is not a failed QA test.']))
    if not any('RA' in r['metadata']['RTImageLabel'].upper() or 'ROT' in r['metadata']['RTImageLabel'].upper() for r in rows if r['kind']=='pf'):
        results.append(dict(test='Rotational picket fence',sources=[],state='not found (optional)',warnings=[]))
    angles=set()
    for row in rows:
        if row['kind']!='pf' or re.search(r'(?:^|[_ -])RA(?:$|[_ -])|ROT',row['metadata']['RTImageLabel'],re.I):continue
        try:angle=float(row['metadata']['GantryAngle'])%360
        except ValueError:continue
        for nominal in [0,90,180,270]:
            if abs((angle-nominal+180)%360-180)<=2:angles.add(nominal)
    for nominal in [0,90,180,270]:
        if nominal not in angles:results.append(dict(test=f'Static picket fence G{nominal}',sources=[],state='not found',warnings=['No static PF image with a matching DICOM gantry angle within 2 degrees.']))
    payload={'version':pylinac.__version__,'configuration':options,'results':results,'inventory':rows,'scanned_files':seen,'source_hashes_verified':len(rows),'elapsed_seconds':round(time.monotonic()-started,2)}
    atomic_json(out/'results.json',payload)
    progress('Generating PDF report');render_report(payload,config)
    return {'computed':sum(r['state']=='computed' for r in results),'not_computed':sum(r['state']!='computed' for r in results),'warning_jobs':sum(any('deprecated' not in w for w in r['warnings']) for r in results),'pdf_sha256':hashlib.sha256(Path(config['pdf']).read_bytes()).hexdigest()}

def render_report(payload,config):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,Image,PageBreak
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.lib.utils import ImageReader
    from xml.sax.saxutils import escape
    styles=getSampleStyleSheet();styles['BodyText'].fontSize=9;styles['BodyText'].leading=12;story=[]
    def p(text,style='BodyText'):story.append(Paragraph(escape(str(text)),styles[style]));story.append(Spacer(1,6))
    def tab(data):
        t=Table([[Paragraph(escape(str(v)),styles['BodyText']) for v in row] for row in data],colWidths=[230,280],repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e4ecf3')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6)]));story.extend([t,Spacer(1,10)])
    p('DICOM Analysis','Title');p(config['label'],'Heading2')
    p('PyLinac '+payload['version']+' | '+config['created']+' | '+str(len(payload['inventory']))+' image inputs; original hashes verified unchanged. Other files are excluded from supported image analysis.')
    tab([['Selection','Configuration']]+[[k,dict(CHOICES[k])[v]] for k,v in payload['configuration'].items()])
    p('Technical review, not clinical release. PF uses combined pair errors to fitted pickets (0.50/0.25 mm reference-script settings); VMAT uses 5 x 150 mm ROIs and +/-2%. Imaging criteria are library defaults, not commissioned site tolerances. Individual missing tests are not failed measurements. An integrated rotational image does not establish angle-resolved arc performance. FC-2 measures field-to-BB center, assuming correct light-field setup. EPID profiles are not water-tank dose validation.')
    from collections import Counter
    tab([['Analysis state','Number of jobs']]+[[state,str(count)] for state,count in Counter(r['state'] for r in payload['results']).items()])
    p('Following pages list every recognized test separately. Unclassified images and missing/ambiguous tests are explicitly listed. All source hashes and detailed ROI data remain in results.json. No worksheet values are modified.')
    def value(v):return 'Unavailable (outside measured range)' if v is None else str(round(v,4)) if isinstance(v,float) else str(v)
    units={'symmetry_horizontal':'Horizontal symmetry (%)','symmetry_vertical':'Vertical symmetry (%)','flatness_horizontal':'Horizontal flatness (%)','flatness_vertical':'Vertical flatness (%)','mlc_skew':'Fitted MLC skew (degrees)','percent_leaves_passing':'Pair measurements within configured tolerance (%)','abs_mean_deviation':'Mean absolute deviation (%)','median_contrast':'Median Michelson contrast (unitless)','median_cnr':'Median CNR (unitless)','percent_integral_uniformity':'Integral uniformity (%)'}
    for r in payload['results']:
        story.append(PageBreak());p(r['test'],'Heading1');p('State: '+r['state']+' | Sources: '+(', '.join(r['sources']) if len(r['sources'])<10 else str(len(r['sources']))+' CT images; see manifest'))
        if r.get('error'):p(r['error'])
        for w in r['warnings']:
            if 'deprecated' not in w and 'resolution wasn' not in w:p('Review: '+w)
        if any('monoton' in w for w in r['warnings']):p('MTF is non-monotonic. Any raw MTF estimate below is exploratory and must not be accepted without reviewing alignment and sampling.')
        d=r.get('data',{});metrics=[]
        if 'max_error_mm' in d:
            keys=['absolute_median_error_mm','max_error_mm','number_of_pickets','mean_picket_spacing_mm','mlc_skew','tolerance_mm','action_tolerance_mm','percent_leaves_passing']
            errors=[abs(x) for a in d['mlc_errors_by_leaf'].values() for x in a]
            metrics.append(['mean_absolute_pair_error_mm',value(sum(errors)/len(errors))])
        elif 'max_deviation_percent' in d:keys=['max_deviation_percent','abs_mean_deviation','tolerance_percent']
        elif 'analysis_type' in d:
            keys=['analysis_type','median_contrast','median_cnr','num_contrast_rois_seen','percent_integral_uniformity']
            if 'mtf_lp_mm' in d:
                mtf=d['mtf_lp_mm'];mtf={k:v for item in mtf for k,v in item.items()} if isinstance(mtf,list) else mtf
                metrics += [['MTF '+k+'% (lp/mm)',value(mtf.get(k))] for k in ['80','50','30']]
        elif 'protocol_results' in d:
            keys=['protocol','field_size_horizontal_mm','field_size_vertical_mm','left_penumbra_mm','right_penumbra_mm','top_penumbra_mm','bottom_penumbra_mm']
            metrics += [[k,value(v)] for k,v in d['protocol_results'].items()]
        elif 'catphan_model' in d:
            keys=['catphan_model','catphan_roll_deg','num_images']
            metrics += [['slice_thickness_mm',value(d['ctp404']['measured_slice_thickness_mm'])],['geometric_mean_distance_mm',value(d['ctp404']['avg_line_distance_mm'])],['MTF50 (lp/mm)',value(d['ctp528']['mtf_lp_mm']['50'])],['uniformity_index (%)',value(d['ctp486']['uniformity_index'])],['low_contrast_rois_seen',str(d['ctp515']['num_rois_seen'])]]
        else:keys=['field_size_x_mm','field_size_y_mm','field_bb_offset_x_mm','field_bb_offset_y_mm','field_epid_offset_x_mm','field_epid_offset_y_mm']
        metrics += [[k,value(d[k])] for k in keys if k in d]
        if metrics:tab([['Metric','Value']]+[[units.get(k,k),v] for k,v in metrics])
        if r.get('plot'):
            path=Path(config['artifacts'])/r['plot'];w,h=ImageReader(str(path)).getSize();scale=min(510/w,280/h)
            story.append(Image(str(path),width=w*scale,height=h*scale))
        p('Detailed ROIs, effective parameters, hashes and warnings are retained in the accompanying results.json. Library colored overlays reflect configured defaults only.')
        if 'catphan_model' in d:
            story.append(PageBreak());p('CBCT HU and uniformity details','Heading1')
            tab([['Material','Measured HU / default nominal HU / difference HU']]+[[k,' / '.join(value(v[a]) for a in ['value','nominal_value','difference'])] for k,v in d['ctp404']['hu_rois'].items()])
            tab([['Uniformity region','Measured HU / standard deviation HU']]+[[k,value(v['value'])+' / '+value(v['stdev'])] for k,v in d['ctp486']['rois'].items()])
    unknown=[r for r in payload['inventory'] if r['kind']=='unclassified']
    if unknown:
        story.append(PageBreak());p('Unclassified image inputs','Heading1')
        p('No test guessed for these images. Use descriptive RT image labels or a reviewed classifier update.')
        tab([['Source','Acquisition label']]+[[r['id'],r['metadata']['RTImageLabel']] for r in unknown])
    def footer(c,doc):
        c.setFont('Helvetica',8);c.drawString(45,25,'Technical DICOM analysis - review required');c.drawRightString(565,25,str(doc.page))
    target=Path(config['pdf']);tmp=Path(config['artifacts'])/'report.partial.pdf'
    SimpleDocTemplate(str(tmp),pagesize=(612,792),leftMargin=51,rightMargin=51,topMargin=40,bottomMargin=50).build(story,onFirstPage=footer,onLaterPages=footer)
    tmp.replace(target)
