from pathlib import Path
import subprocess,json,shutil,html
p=Path('output/demo_video/recordings/edit/preview_v1');a=p/'assets';base=Path.cwd();n=Path('output/demo_video/recordings/edit/narration');m=Path('output/demo_video/recordings/edit/music/technology-epic-corporate-513985.mp3')
# Extend approved track, retaining its ending; one 1-second crossfade. Subjective seam review pending.
subprocess.run(['ffmpeg','-v','error','-y','-i',str(m),'-filter_complex','[0:a]asplit=2[a][b];[a]atrim=0:65,asetpts=PTS-STARTPTS[x];[b]atrim=start=5.857125,asetpts=PTS-STARTPTS[y];[x][y]acrossfade=d=1:c1=tri:c2=tri,apad,atrim=0:145[out]','-map','[out]','-c:a','pcm_s16le',str(a/'music_extended.wav')],check=True)
opening=Path('output/demo_video/recordings/edit/voice_audition/opening_roderic.mp3');shutil.copy(opening,a/'opening.mp3')
for i in range(3,13):shutil.copy(n/f'P{i:02}.mp3',a/f'P{i:02}.mp3')
shots=json.loads(Path('docs/demo/SCRIPT_SHOTS.json').read_text(encoding='utf-8'))['shots'];edl=json.loads((p/'edit_decisions.json').read_text(encoding='utf-8'))
shots[0].update(start=0,end=8,duration=8);shots[1].update(start=8,end=22,duration=14)
words=[('One moment.','The whole story.'),('Across sites.','Connected QA.'),('Your team.','Your machines.'),('Shared standards.','Made local.'),('Keep Excel.','Expand the view.'),('Bring history','forward.'),('Beyond the','spreadsheet.'),('Evidence you','can inspect.'),('See the','pattern.'),('The pattern.','And the detail.'),('Shared. Local.','Connected.'),('Keep the precision.','See the pattern.')]
notes=['Normalized output, in context.','An organized history for every linac.','Identity, configuration and scoped access.','Golden templates become linac masters.','Your calculations. Your instruments.','New runs and historical monthly imports.','Real images. Inspectable analysis.','Results, overlays and technical context.','Choose the months. Choose the tests.','Charts, numbers and print choices.','From the first template to the long view.','']
root=[]
for i,shot in enumerate(shots):
 sid=shot['id'];d=shot['duration'];st=shot['start'];headline=(' '.join(html.escape(w) for w in words[i]) if sid=='P09' else '<br>'.join(html.escape(w) for w in words[i]));end=sid=='P12'
 diagram=''
 if sid=='P02':diagram='<img id="P02-diagram" class="clip" data-start="0" data-duration="4" src="assets/structure.svg" style="position:absolute;left:650px;top:190px;width:1150px;height:750px;object-fit:contain" />'
 if sid=='P11':diagram='<img id="P11-diagram" class="clip" data-start="0" data-duration="3" src="assets/workflow.svg" style="position:absolute;left:650px;top:190px;width:1150px;height:710px;object-fit:contain" />'
 if end:
  content=f'<div id="{sid}-lockup"><img src="assets/logo-icon.png" alt=""/><h1 data-var-text="platform-name">QA Platform</h1><p>{html.escape(words[i][0])}<br>{html.escape(words[i][1])}</p></div>'
 else:
  content=f'<div class="eyebrow">{i+1:02} / {['THE REVEAL','CONNECTED QA','SETTING','TEMPLATES','EXCEL','HISTORY','DICOM ANALYSIS','EVIDENCE','TRENDS','REPORTS','WORKFLOW',''][i]}</div><h1 id="{sid}-headline">{headline}</h1><p class="note">{notes[i]}</p>'
 extra='#P09-headline{top:230px;width:1500px;font-size:78px;}#P09-headline br{display:none}#P09-copy .eyebrow{top:164px}#P09-copy .note{left:1000px;top:215px;width:800px}' if sid=='P09' else ''
 scene=f'''<template><style>{extra}
 #root{{position:absolute;inset:0;font-family:Geist,Inter,sans-serif;color:#f5f5f7;pointer-events:none;}}
 .eyebrow{{position:absolute;left:120px;top:270px;width:440px;color:#83bbff;font-size:28px;letter-spacing:2px;line-height:1.4;}}
 h1{{position:absolute;left:120px;top:340px;width:490px;font-size:76px;line-height:1.06;font-weight:500;letter-spacing:-3px;}}
 .note{{position:absolute;left:120px;top:660px;width:420px;font-size:28px;line-height:1.45;color:#bfc7d2;}}
 #{sid}-lockup{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:28px;background:#19191c;}}
 #{sid}-lockup img{{width:108px;height:108px;object-fit:contain;}}
 #{sid}-lockup h1{{position:static;width:auto;font-size:100px;text-align:center;}}
 #{sid}-lockup p{{font-size:46px;line-height:1.3;text-align:center;color:#bfc7d2;letter-spacing:-1px;}}
 </style><div id="root" data-composition-id="{sid}" data-duration="{d}" data-hold="intentional reading and end-card hold" data-width="1920" data-height="1080"><div id="{sid}-copy" class="clip" data-start="0" data-duration="{d}" data-track-index="1">{content}</div>{diagram}</div>
 <script>const tl=gsap.timeline({{paused:true}});tl.fromTo('#{sid}-copy',{{opacity:0}},{{opacity:1,duration:0.35,ease:'power2.out'}},0);tl.fromTo('#{sid}-copy h1',{{y:25}},{{y:0,duration:0.65,ease:'power3.out'}},0);tl.to('#{sid}-copy',{{opacity:0,duration:0.2}}, {d-.2});window.__timelines['{sid}']=tl;</script></template>'''
 (p/'compositions'/f'{sid}.html').write_text(scene,encoding='utf-8')
 root.append(f'<div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" style="z-index:5"></div>')
 for j,item in enumerate(x for x in edl if x['scene']==sid):
  t=st+item['start'];dur=item['duration'];
  if sid=='P11' and j==0:continue
  root.append(f'<video id="{sid}-v{j}" class="clip screen" src="{item["src"]}" data-start="{t}" data-duration="{dur}" data-track-index="0" muted playsinline></video>')
  root.append(f'<div id="{sid}-label{j}" class="clip source-label" data-start="{t}" data-duration="{dur}" data-track-index="2">{html.escape(item["label"])}</div>')
voices=[('opening',.8,15.412219)]+[(x['id'],next(s['start'] for s in shots if s['id']==x['id'])+.85,x['duration']) for x in json.loads((n/'generated.json').read_text(encoding='utf-8'))]
for id,st,d in voices:root.append(f'<audio id="voice-{id}" src="assets/{id}.mp3" data-start="{st}" data-duration="{d}" data-track-index="3" data-volume="0.794" data-fade-in="0.03" data-fade-out="0.03" data-audio-group="voiceover"></audio>')
points=[{'t':0,'v':.19}]
for _,st,d in voices:points += [{'t':max(0,st-.18),'v':.19},{'t':st,'v':.075},{'t':st+d,'v':.075},{'t':st+d+.3,'v':.19}]
points.sort(key=lambda x:x['t']);auto=html.escape(json.dumps({'version':1,'lanes':[{'target':'volume','points':points}]}),quote=True)
root.append(f'<audio id="music" src="assets/music_extended.wav" data-start="0" data-duration="145" data-track-index="4" data-volume="1" data-fade-in="0.5" data-fade-out="2.8" data-automation="{auto}" data-audio-group="music"></audio>')
root.append('<hf-audio-group id="voiceover"></hf-audio-group><hf-audio-group id="music"></hf-audio-group>')
css='''[id^=P09-v]{left:120px!important;top:340px!important;width:1680px!important;height:570px!important}[id^=P09-label]{left:120px!important;width:1680px!important}@font-face{font-family:Geist;src:url('assets/fonts/geist-regular.ttf')}@font-face{font-family:Geist;src:url('assets/fonts/geist-medium.ttf');font-weight:500}*{box-sizing:border-box;margin:0;padding:0}html,body{width:1920px;height:1080px;overflow:hidden;background:#19191c}#root{position:relative;width:1920px;height:1080px;font-family:Geist,Inter,sans-serif;color:#f5f5f7}.ground{position:absolute;inset:0;background:#19191c}.brand{position:absolute;left:120px;top:83px;display:flex;gap:17px;align-items:center;font-size:28px;letter-spacing:.2px}.brand img{width:38px;height:38px;object-fit:contain}.rule{position:absolute;left:120px;right:120px;top:150px;height:1px;background:#434750}.screen{position:absolute;left:650px;top:180px;width:1150px;height:730px;object-fit:contain;background:#19191c;border:1px solid #434750;border-radius:14px;z-index:2}.source-label{position:absolute;left:650px;top:936px;width:1150px;font-size:28px;line-height:1.3;color:#bfc7d2;z-index:6}.draft{position:absolute;right:120px;top:92px;font-size:28px;letter-spacing:2px;color:#bfc7d2}'''
(p/'index.html').write_text('<!doctype html><html lang="en" data-composition-variables=\'[{"id":"platform-name","type":"string","label":"Platform name","default":"QA Platform"}]\'><head><meta charset="utf-8"><script src="assets/gsap.min.js"></script><style>'+css+'</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="145" data-width="1920" data-height="1080" data-fps="30"><div class="ground"></div><div class="brand"><img src="assets/logo-icon.png" alt=""/><span>QA PLATFORM</span></div><div class="rule"></div><div class="draft">REVIEW 01</div>'+''.join(root)+'</div><script>const tl=gsap.timeline({paused:true});tl.fromTo(".rule",{scaleX:.05,transformOrigin:"left"},{scaleX:1,duration:1,ease:"power3.out"},0);window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;</script></body></html>',encoding='utf-8')
(p/'voice_schedule.json').write_text(json.dumps(voices,indent=2),encoding='utf-8')
print('Built 12 editable scenes, '+str(len(edl))+' source shots, '+str(len(voices))+' voice tracks.')
