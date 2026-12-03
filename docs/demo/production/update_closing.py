from pathlib import Path
import shutil,json,re,html,subprocess,hashlib
p=Path('output/demo_video/recordings/edit/preview_v1');a=p/'assets'
source=Path('static/media/linac-intro-scene2-charcoal.webm');shutil.copy(source,a/'closing-sketch.webm')
bg=Path('templates/qa/precision_background.html').read_text(encoding='utf-8');bg=re.sub(r'{%.*?%}','',bg).strip()
css='''#root{position:absolute;inset:0;background:#19191c;color:#f5f5f7;font-family:Geist,Inter,sans-serif;overflow:hidden}
.precision-background{position:absolute;inset:0;overflow:hidden;pointer-events:none;color:#78b8df;opacity:.32;z-index:0}.precision-background>svg{width:100%;height:100%;fill:none;stroke:currentColor;stroke-width:1}.technical-grid{opacity:.2}.precision-orbit{opacity:.7}.precision-background>svg.precision-detector{position:absolute;right:-30px;bottom:8px;width:360px;height:280px;opacity:.85}.orbit-turn,.beam-direction,.beam-aperture{transform-origin:0 0}
#P12-sketch-feather{position:absolute;left:717px;top:108px;width:486px;height:864px;z-index:1;mask-image:linear-gradient(to right,transparent,#000 20%,#000 80%,transparent),linear-gradient(to bottom,transparent,#000 17%,#000 83%,transparent);mask-composite:intersect;-webkit-mask-image:linear-gradient(to right,transparent,#000 20%,#000 80%,transparent),linear-gradient(to bottom,transparent,#000 17%,#000 83%,transparent);-webkit-mask-composite:source-in}
#P12-sketch{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:transparent}
#P12-copy{position:absolute;inset:0;z-index:2}#P12-lockup{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:28px}
#P12-lockup img{width:108px;height:108px;object-fit:contain}#P12-lockup h1{font-size:100px;font-weight:500;letter-spacing:-3px;text-align:center}#P12-lockup p{font-size:46px;line-height:1.3;text-align:center;color:#bfc7d2;letter-spacing:-1px}'''
scene='''<template><style>'''+css+'''</style><div id="root" data-composition-id="P12" data-duration="12" data-width="1920" data-height="1080" data-hold="Readable closing lockup after the intro sketch">'''+bg+'''<div id="P12-sketch-feather"><video id="P12-sketch" class="clip" src="assets/closing-sketch.webm" data-start="0.2" data-duration="4.266" data-track-index="0" muted playsinline></video></div><div id="P12-copy" class="clip" data-start="4.8" data-duration="7.2" data-track-index="1"><div id="P12-lockup"><img src="assets/logo-icon.png" alt=""/><h1 data-var-text="platform-name">QA Platform</h1><p>Keep the precision.<br>See the pattern.</p></div></div></div><script>
const tl=gsap.timeline({paused:true});
tl.fromTo('#P12-sketch-feather',{opacity:0},{opacity:1,duration:.34},.2);
tl.to('#P12-sketch-feather',{opacity:0,duration:.52,ease:'power1.inOut'},3.94);
tl.fromTo('#P12-lockup',{opacity:0,y:18},{opacity:1,y:0,duration:.7,ease:'power2.out'},4.8);
tl.fromTo('.orbit-turn',{rotation:0},{rotation:27,duration:12,ease:'none'},0);
tl.fromTo('.signal-travel',{x:0},{x:280,duration:12,ease:'none'},0);
tl.fromTo('.beam-direction',{rotation:-52},{rotation:4,duration:12,ease:'sine.inOut'},0);
tl.fromTo('.beam-aperture',{scaleX:.12},{scaleX:.9,duration:12,ease:'sine.inOut'},0);
tl.fromTo('.precision-scan',{x:0},{x:33,duration:12,ease:'sine.inOut'},0);
tl.fromTo('.detector-slice',{y:0},{y:120,duration:12,ease:'sine.inOut'},0);
window.__timelines['P12']=tl;</script></template>'''
(p/'compositions/P12.html').write_text(scene,encoding='utf-8')
f=p/'index.html';s=f.read_text(encoding='utf-8');s=s.replace('data-duration="145"','data-duration="150"');s=re.sub(r'(<div id="P12"[^>]*data-duration=")7(")',r'\g<1>12\2',s);s=s.replace('id="voice-P12" src="assets/P12.mp3" data-start="138.85"','id="voice-P12" src="assets/P12.mp3" data-start="143.85"')
# Root generation floats can serialize 138.85 exactly; enforce by tag rather than assumption.
s=re.sub(r'(<audio id="voice-P12"[^>]*data-start=")[^"]+',r'\g<1>143.85',s)
m=re.search(r'<audio id="music"[^>]*>',s).group();auto=re.search(r'data-automation="([^"]+)"',m);j=json.loads(html.unescape(auto.group(1)))
schedule_for_gain=json.loads((p/'voice_schedule.json').read_text(encoding='utf-8'))
points=[{'t':0,'v':.19}]
for name,st,d in schedule_for_gain:
 if name=='P12':st=143.85
 points += [{'t':max(0,st-.18),'v':.19},{'t':st,'v':.075},{'t':st+d,'v':.075},{'t':st+d+.3,'v':.19}]
points.sort(key=lambda q:q['t']);j['lanes'][0]['points']=points
new=m.replace(auto.group(1),html.escape(json.dumps(j),quote=True));s=s.replace(m,new);f.write_text(s,encoding='utf-8')
schedule=json.loads((p/'voice_schedule.json').read_text(encoding='utf-8'))
for row in schedule:
 if row[0]=='P12':row[1]=143.85
(p/'voice_schedule.json').write_text(json.dumps(schedule,indent=2),encoding='utf-8')
music=Path('output/demo_video/recordings/edit/music/technology-epic-corporate-513985.mp3')
subprocess.run(['ffmpeg','-v','error','-y','-i',str(music),'-filter_complex','[0:a]asplit=2[a][b];[a]atrim=0:70,asetpts=PTS-STARTPTS[x];[b]atrim=start=5.857125,asetpts=PTS-STARTPTS[y];[x][y]acrossfade=d=1:c1=tri:c2=tri,apad,atrim=0:150[out]','-map','[out]','-c:a','pcm_s16le',str(a/'music_extended.wav')],check=True)
(p/'closing_provenance.json').write_text(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'background_source':'templates/qa/precision_background.html','treatment':'Existing calibrated charcoal alpha, same site feathering. No recolor or new generation. Deterministic finite animation adaptation of actual site background.','timing':'Closing 138–150; sketch 138.2–142.466; lockup from142.8; voice143.85. Other scenes unchanged.'},indent=2),encoding='utf-8')
print('Updated closing to website sketch, then lockup; duration 150s.')
