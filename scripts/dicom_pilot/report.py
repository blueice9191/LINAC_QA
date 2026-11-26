"""Build a review PDF from the read-only pilot's retained numerical results."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'output/dicom_pilot'
PDF=ROOT/'output/pdf/DICOM_analysis_feasibility_2026-11-25.pdf'
PDF.parent.mkdir(parents=True,exist_ok=True)
rows=json.loads((OUT/'inventory.json').read_text())
results=json.loads((OUT/'results.json').read_text())
source={r['id']:r for r in rows}
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='SmallNote',fontName='Helvetica',fontSize=8,leading=11,spaceAfter=7,textColor=colors.HexColor('#45566a')))
styles['BodyText'].fontSize=9;styles['BodyText'].leading=13;styles['BodyText'].spaceAfter=8
styles['Heading1'].textColor=colors.HexColor('#16354e')
story=[]
def p(text,style='BodyText'):
    story.append(Paragraph(escape(str(text)),styles[style]))
def table(data,widths=None):
    cells=[[Paragraph(escape(str(v)),styles['SmallNote']) for v in row] for row in data]
    t=Table(cells,colWidths=widths or [255,255],repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6edf3')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#9aabba')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7fa')])]))
    story.extend([t,Spacer(1,10)])
def picture(path,maxh=270):
    path=OUT/path
    if not path.exists():p('Diagnostic image unavailable.');return
    w,h=ImageReader(str(path)).getSize(); scale=min(510/w,maxh/h)
    story.extend([Image(str(path),width=w*scale,height=h*scale),Spacer(1,8)])
def newpage(title):
    if story:story.append(PageBreak())
    p(title,'Heading1')
def f(v,n=3):return 'Unavailable' if v is None else f'{v:.{n}f}'

newpage('DICOM analysis feasibility')
p('Standalone technical assessment | November 25, 2026','Heading2')
p('All requested analysis families produced numerical outputs: 20 analysis jobs using 21 planar images and one 88-slice CBCT volume. One RT structure set was inventoried but not used for these image-quality tests.')
p('Review results, not clinical clearance. The user confirmed Millennium120, CatPhan604, QC-3, QC kV-1 and FC-2; image geometry/pattern review agrees. The application, database and original DICOM files were not changed.')
table([['Analysis','Principal result / review status'],
 ['Static picket fence G0 / G90 / G180 / G270','Maximum pair errors: 0.061 / 0.089 / 0.071 / 0.080 mm; confirmed Millennium 120 geometry.'],
 ['Rotational integrated picket fence','Maximum pair error 0.092 mm; mean absolute error 0.025 mm; median 0.021 mm. One integrated RA image; not an angle-resolved arc analysis.'],
 ['DRGS / DRMLC','Maximum deviations 1.139% / 0.352%; within the reference scripts\' configured +/-2% threshold.'],
 ['CBCT - confirmed CatPhan604','Slice thickness 1.928 mm; geometric mean 49.834 mm; MTF50 0.288 lp/mm.'],
 ['kV / MV image quality','Both kV and MV images computed; first kV MTF is non-monotonic and withheld from reliable interpretation.'],
 ['Flatness / symmetry','6X, 10X, 6X FFF EPID profiles computed; not dose-calibrated water-tank measurements.'],
 ['Light / radiation reference','Six images computed with four-BB FC-2 geometry. Largest absolute center offset component: 0.253 mm.']])
p('Compatibility: Python 3.13.7 with PyLinac 3.50.0 successfully imported and completed the analyses. Installed in .runtime/pylinac-py313, isolated from the website environment. Exact dependency versions are retained with the results.')
p('Source data were acquired in March 2025. These are existing example measurements, not newly performed QA. No patient identifier values are included in this report.','SmallNote')

newpage('Identification, methods and limits')
p('Files were classified by RTImageLabel, acquisition date, beam description, gantry angle, series UID, image dimensions and visual phantom/pattern review. This pilot uses a reviewed sample-specific manifest; it is not a validated universal automatic classifier.')
table([['Family','Evidence and interpretation'],['Picket fence','MLC G0/G90/G180/G270 and T1.1_PF_RA labels plus visible pickets. Static jaw span is 390 mm, supporting Millennium120 rather than HD120; metadata does not encode leaf boundaries.'],['VMAT','DRGS image pair and ST (speed test) pair; open/modulated patterns reviewed. ST is interpreted as DRMLC, consistent with the reference script.'],['Planar IQ','Visible Standard Imaging QC-kV and QC-3 patterns; kV images have the same acquisition label but different orientations and are kept separate.'],['Light/radiation','Four corner BB positions fit FC-2 geometry. Requires confirmation that BBs were aligned to the light field during acquisition.'],['CBCT','88-slice single CT series. Nine material-insert pattern and module locations are consistent with CatPhan604; model confirmed by the user.']])
p('MLC identity was confirmed by the user. MLC handling: built-in Millennium120 has 40 central 5 mm pairs and 10 outer 10 mm pairs per side; built-in HD120 has 32 central 2.5 mm pairs and 14 outer 5 mm pairs per side. Your legacy script instead specifies 13/32/13 (58 pairs). That custom layout was not silently reused for this different sample machine. No HD dataset was validated in this pilot.')
p('Picket fence: 0.50 mm tolerance, 0.25 mm action threshold from your reference scripts; combined pair-center residuals to fitted pickets, not separate bank positioning or absolute planned-position validation. Fitted skew is reported separately.')
p('VMAT: 5 x 150 mm ROIs and +/-2% threshold from your scripts. Planar IQ uses library defaults: Michelson contrast, contrast threshold 0.05, high-contrast threshold 0.5 and visibility threshold 100. CBCT defaults: HU +/-40, scaling +/-1 mm, thickness +/-0.2 mm, CNR threshold 15 and visibility threshold 0.15. These settings are not approved site acceptance criteria.')
p('Field profiles: VARIAN flatness = 100(Dmax-Dmin)/(Dmax+Dmin), symmetry is the signed largest opposing-point difference / central-axis value over the central 80% of the detected field. Coordinates are image horizontal/vertical, not certified IEC axes. FFF flatness is retained only as descriptive output.')
p('Warnings are retained in results.json, including library dependency deprecations. VMAT division-by-zero warnings occurred during full-image ratio processing; all reported segment metrics are finite and independently recomputed from segment ratios. No input repair or image editing was performed.','SmallNote')

for r in results:
    key=r['key']; d=r.get('data',{})
    newpage(key.replace('_',' '))
    ids=r['sources']
    if len(ids)<10:
        p('Sources: '+'; '.join(i+' | '+source[i]['metadata'].get('RTImageLabel','')+' | '+source[i]['metadata'].get('AcquisitionDate','') for i in ids),'SmallNote')
    else:p('Sources: 88 CT slices in one series, IMG012-IMG099. RTSTRUCT IMG100 excluded.','SmallNote')
    p(r['note'],'SmallNote')
    if not d:p(r.get('error','No numerical data'));continue
    data=[['Metric','Computed value']]
    if key.startswith('PF'):
        errors=[abs(v) for values in d['mlc_errors_by_leaf'].values() for v in values]
        data += [['Median / maximum absolute error (mm)',f(d['absolute_median_error_mm'])+' / '+f(d['max_error_mm'])],['Pickets / analyzed leaf pairs',str(d['number_of_pickets'])+' / '+str(len(d['mlc_positions_by_leaf']))],['Mean picket spacing (mm)',f(d['mean_picket_spacing_mm'])],['Fitted MLC skew (degrees)',f(d['mlc_skew'])],['Within configured 0.50 mm threshold',f(d['percent_leaves_passing'],1)+'% of evaluated pair measurements']]
        data += [['Mean absolute pair error (mm)',f(sum(errors)/len(errors))]]
    elif key in ['DRGS','DRMLC']:
        data += [['Maximum / mean absolute deviation (%)',f(d['max_deviation_percent'])+' / '+f(d['abs_mean_deviation'])],['Configured threshold / evaluated segments','+/-2% / '+str(len(d['segment_data']))],['Segment deviations (%)',', '.join(f(x['r_dev']) for x in d['segment_data'])]]
    elif key.startswith('IQ'):
        mtf={k:v for item in d['mtf_lp_mm'] for k,v in item.items()}
        data += [['Phantom interpretation',d['analysis_type']],['Median Michelson contrast / CNR',f(d['median_contrast'])+' / '+f(d['median_cnr'])],['Low-contrast ROIs detected',str(d['num_contrast_rois_seen'])+' of '+str(len(d['low_contrast_rois']))+' at default visibility threshold'],['MTF50 (lp/mm)',('WITHHELD - non-monotonic MTF; raw estimate '+f(mtf.get('50'))) if key=='IQ_IMG102' else f(mtf.get('50'))],['Integral uniformity (%)',f(d['percent_integral_uniformity'])]]
        p('Null MTF values mean outside the measured MTF range, not zero resolution. IMG102 shows an rMTF overshoot/non-monotonic curve; alignment, orientation and sampling require review before using this value.','SmallNote')
    elif key.startswith('Field'):
        q=d['protocol_results']
        data += [['Beam',source[ids[0]]['metadata']['RTImageDescription'].splitlines()[0]],['Horizontal / vertical field width (mm)',f(d['field_size_horizontal_mm'])+' / '+f(d['field_size_vertical_mm'])],['Horizontal / vertical flatness (%)',f(q['flatness_horizontal'])+' / '+f(q['flatness_vertical'])],['Horizontal / vertical symmetry (%)',f(q['symmetry_horizontal'])+' / '+f(q['symmetry_vertical'])]]
    elif key.startswith('Light'):
        data += [['Horizontal / vertical field width (mm)',f(d['field_size_x_mm'])+' / '+f(d['field_size_y_mm'])],['Field minus BB center, horizontal / vertical (mm)',f(d['field_bb_offset_x_mm'])+' / '+f(d['field_bb_offset_y_mm'])],['Field minus EPID center, horizontal / vertical (mm)',f(d['field_epid_offset_x_mm'])+' / '+f(d['field_epid_offset_y_mm'])],['Detection method',d['bb_detection_method']]]
        p('This is field-center coincidence with a BB reference, not a complete four-edge light/radiation congruence certification. Field widths are reported separately; no light-edge observation is encoded in DICOM.','SmallNote')
    elif key.startswith('CBCT'):
        data += [['Model / slices / roll (degrees)',d['catphan_model']+' / '+str(d['num_images'])+' / '+f(d['catphan_roll_deg'])],['Slice thickness / nominal DICOM spacing (mm)',f(d['ctp404']['measured_slice_thickness_mm'])+' / 1.988'],['Mean geometric line distance (mm)',f(d['ctp404']['avg_line_distance_mm'])],['MTF50 (lp/mm)',f(d['ctp528']['mtf_lp_mm']['50'])],['Uniformity index (%) / integral nonuniformity',f(d['ctp486']['uniformity_index'])+' / '+f(d['ctp486']['integral_non_uniformity'],5)],['Low contrast ROIs seen',str(d['ctp515'].get('num_rois_seen','See raw results'))]]
    table(data)
    if r.get('plot'):picture(r['plot'],285)
    notable=[w for w in r['warnings'] if not ('deprecated' in w or 'resolution wasn' in w)]
    if notable:p('Review flags: '+' | '.join(notable),'SmallNote')
    p('Computation completed; clinical acceptance is not asserted. Detailed effective parameters and warnings are retained in results.json.','SmallNote')
    if key.startswith('CBCT'):
        newpage('CBCT material and uniformity details')
        table([['Insert','Measured HU','Nominal HU','Difference HU']]+[[n,f(x['value'],1),f(x['nominal_value'],1),f(x['difference'],1)] for n,x in d['ctp404']['hu_rois'].items()],[140,120,120,130])
        p('Nominal material values are PyLinac defaults; the largest absolute HU difference here is 18 HU. These are not a site-specific commissioned baseline.')
        table([['Uniformity ROI','Measured HU','ROI standard deviation HU']]+[[n,f(x['value'],1),f(x['stdev'],2)] for n,x in d['ctp486']['rois'].items()],[170,170,170])
        p('Uniformity ROI range: 10 to 34 HU (24 HU spread). Slice thickness is compared with the DICOM nominal spacing for context only. The volume spans approximately 173 mm; module locations and ROI overlays were inspected.')

newpage('Source index and reproducibility')
p('All 110 source-file SHA-256 values and paths are retained in inventory.json. Source verification recomputed every hash after analysis. RTSTRUCT was inventoried but excluded from image-analysis inputs. The inventory deliberately omits patient identifier values.')
table([['ID','Acquisition label / role','Date']]+[[r['id'],r['metadata'].get('RTImageLabel',''),r['metadata'].get('AcquisitionDate','')] for r in rows if r['metadata'].get('Modality')=='RTIMAGE'],[65,360,85])
p('CT IMG012-IMG099: one 88-slice series; approximately 0.908 mm in-plane pixels and 1.988 mm slice spacing. IMG100: accompanying RT structure set. Only image-derived QA metrics are analyzed.','SmallNote')
newpage('Reproduce, review, then integrate')
p('Standalone environment: .runtime/pylinac-py313/Scripts/python.exe. Run scripts/dicom_pilot/inventory.py, then scripts/dicom_pilot/analyze.py --mlc millennium, then scripts/dicom_pilot/verify.py and scripts/dicom_pilot/report.py. Paths are project-relative. Use --mlc hd only for a confirmed HD120 dataset; this pilot does not demonstrate HD validation.')
p('Retained artifacts under output/dicom_pilot: inventory.json, results.json, analysis_log.txt, verification.json, environment.json, requirements-lock.txt and diagnostic PNGs. The source-specific manifest resolves each image through inventory IDs. For new datasets the labels and geometry must be classified again, not blindly matched by list position.')
p('MLC/phantom identities are now confirmed by the user. Before platform integration: review the first kV MTF anomaly; agree site tolerances and workbook result destinations; define duplicate/re-analysis and provenance rules; validate against trusted independent reference results. Future classifier should combine metadata and image pattern evidence with a review queue for uncertain cases. No DICOM processing button or saved QA report has been changed in the application.')
p('Official primary references','Heading2')
for label,url in [
 ('PyLinac source','https://github.com/jrkerns/pylinac'),
 ('Package release metadata','https://pypi.org/project/pylinac/3.50.0/'),
 ('Installation / Python support','https://pylinac.readthedocs.io/en/latest/installation.html'),
 ('Picket fence','https://pylinac.readthedocs.io/en/latest/picketfence.html'),
 ('VMAT','https://pylinac.readthedocs.io/en/latest/vmat_docs.html'),
 ('Planar image / FC-2','https://pylinac.readthedocs.io/en/latest/planar_imaging.html'),
 ('CatPhan','https://pylinac.readthedocs.io/en/latest/cbct.html'),
 ('Field analysis','https://pylinac.readthedocs.io/en/latest/field_analysis.html')]:p(label+': '+url,'SmallNote')
p('References accessed November 25, 2026. The latest documentation identifies itself as 3.51.0; execution used installed 3.50.0 source/signatures and the retained environment lock.','SmallNote')

def footer(canvas,doc):
    canvas.saveState();canvas.setStrokeColor(colors.HexColor('#c6d2dc'));canvas.line(42,40,570,40)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#566577'))
    canvas.drawString(42,27,'DICOM feasibility | Technical review - not clinical release')
    canvas.drawRightString(570,27,str(doc.page));canvas.restoreState()
SimpleDocTemplate(str(PDF),pagesize=(612,792),rightMargin=51,leftMargin=51,topMargin=40,bottomMargin=55,title='DICOM analysis feasibility - November 25, 2026',author='QA Platform technical assessment').build(story,onFirstPage=footer,onLaterPages=footer)
print(PDF)
