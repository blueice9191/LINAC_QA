from pathlib import Path
import subprocess,json,re,shutil
base=Path.cwd();p=base/'output/demo_video/recordings/edit/preview_v1';a=p/'assets';a.mkdir(exist_ok=True);(a/'fonts').mkdir(exist_ok=True);(p/'compositions').mkdir(exist_ok=True)
shutil.copy('static/geist-regular.ttf',a/'fonts/geist-regular.ttf');shutil.copy('static/geist-medium.ttf',a/'fonts/geist-medium.ttf')
gsap=next(Path('C:/Users/hairo/AppData/Local/npm-cache/_npx').rglob('gsap.min.js'));shutil.copy(gsap,a/'gsap.min.js')
shutil.copy(next(Path('AllSites/Logo').glob('icon_*.png')),a/'logo-icon.png')
for name in ['structure','workflow']:
 h=Path(f'docs/demo/diagrams/{name}-dark.html').read_text(encoding='utf-8');svg=h[h.index('<svg'):h.index('</svg>')+6];css=h[h.index('<style>')+7:h.index('</style>')];svg=svg.replace('><title','><style>'+css+'</style><title',1);(a/(name+'.svg')).write_text(svg,encoding='utf-8')
sel=base/'output/demo_video/recordings/edit';raw=base/'output/demo_video/recordings'
def s(folder,file):return sel/folder/'selects'/file
# Scene, local time, duration, source, source offset, crop, label. Coordinates are editorial crops only.
items=[
('P01',0,3,s('trending','R08c_charts.mp4'),1,(330,90,1100,310),'Normalized output · retained example'),
('P01',3,5,s('trending','R08c_charts.mp4'),2,(300,80,1300,760),'Months become a pattern'),
('P02',4,5,raw/'R02_sites_shelf_take02.mp4',14,(290,180,1320,890),'Books organize the years'),
('P02',9,5,raw/'R02_sites_shelf_take02.mp4',22,(290,180,1320,890),'QA records stay with their linac'),
('P03',0,2,s('setting','R03a_theme.mp4'),8,(300,90,1300,900),'Personal themes'),
('P03',2,2,s('setting','R03b_logo_icon.mp4'),3,(300,70,1300,900),'Organization identity'),
('P03',4,2,s('setting','R03c_add_site.mp4'),3,(460,100,1000,850),'Sites'),
('P03',6,3,s('setting','R03d_add_linac.mp4'),9,(460,100,1000,850),'Linacs and MLC types'),
('P03',9,3,s('setting','R03e_user_assignments.mp4'),5,(440,100,1000,850),'Scoped user assignments'),
('P04',0,4,s('templates','R04a_overview.mp4'),0,(300,20,1300,950),'Golden monthly and annual templates'),
('P04',4,6,s('templates','R04b_inherit.mp4'),5,(450,80,1050,850),'Inherit to an assigned linac'),
('P04',10,3,raw/'Templates.mp4',40,(300,100,1300,950),'An independent linac master'),
('P05',0,7,s('linac_template_take02','R04e_excel_customization.mp4'),2,(60,130,1120,830),'Excel customization · demonstration master'),
('P05',7,6,s('templates','R04c_tracking.mp4'),2,(410,30,1090,960),'Choose what the platform tracks'),
('P06',0,4,s('qa_workflow','R06a_create.mp4'),3,(340,60,1240,900),'Start a monthly QA workbook'),
('P06',4,4,s('qa_workflow','R06d_import_review.mp4'),5,(310,0,1300,1000),'Review historical matches · wait shortened'),
('P06',8,4,raw/'QA_ImportHistoryRecords.mp4',110,(300,110,1300,930),'Bring prior months into the book'),
('P07',0,5,s('dicom','R07a_setup.mp4'),8,(530,10,950,990),'MLC, phantom and source-folder choices'),
('P07',5,3,s('dicom','R07b_completion.mp4'),8,(430,30,1090,950),'Analysis complete · wait shortened'),
('P07',8,7,raw/'DICOM_Report.mp4',7,(470,110,950,950),'Picket fence · retained example results'),
('P08',0,5,s('dicom','R07e_light_dose.mp4'),0,(470,80,950,950),'Imaging and light / radiation evidence'),
('P08',5,6,raw/'DICOM_Report.mp4',24,(470,110,950,950),'CBCT analysis · technical review'),
('P09',0,4,s('trending','R08a_options.mp4'),5,(300,10,1280,990),'Choose the months and tests'),
('P09',4,6,s('trending','R08c_charts.mp4'),0,(300,70,1300,940),'Normalized output · retained example'),
('P09',10,6,s('trending','R08e_pdf.mp4'),0,(460,60,1070,980),'A longer view of machine performance'),
('P10',0,5,s('trending','R08e_pdf.mp4'),5,(450,30,1080,1000),'Compact month-by-energy tables'),
('P10',5,4,s('trending','R08d_print.mp4'),0,(420,80,1050,920),'Select report content'),
('P10',9,4,raw/'Trend_Report.mp4',7,(450,90,1080,980),'Print-ready detail · preview'),
('P11',0,3,s('templates','R04a_overview.mp4'),1,(300,20,1300,950),'Shared standards'),
('P11',3,4,s('linac_template_take02','R04e_excel_customization.mp4'),8,(60,130,1120,830),'Local control'),
('P11',7,4,s('trending','R08c_charts.mp4'),3,(300,70,1300,940),'Connected evidence')]
manifest=[]
for i,(scene,t,d,source,offset,crop,label) in enumerate(items):
 name=f'{scene}_{i:02}.mp4';out=a/name
 if not out.exists():
  x,y,w,h=crop;vf=f'setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1280:900:force_original_aspect_ratio=decrease,pad=1280:900:(ow-iw)/2:(oh-ih)/2:color=0x19191c,fps=30,tpad=stop_mode=clone:stop_duration=1,setsar=1'
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(offset),'-i',str(source),'-t',str(d),'-an','-vf',vf,'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
 manifest.append(dict(scene=scene,start=t,duration=d,src='assets/'+name,source=str(source.relative_to(base)),source_offset=offset,crop=crop,label=label))
 print(name,flush=True)
(p/'edit_decisions.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
