from pathlib import Path
import subprocess,json,re
import numpy as np
p=Path('output/demo_video/recordings/edit/preview_v1');rate=44100;total=float(re.search(r'id="root"[^>]*data-duration="([^"]+)"',(p/'index.html').read_text(encoding='utf-8')).group(1));count=round(total*rate)
# Reference-only audio mix mirrors the authored volume envelopes for level verification.
def decode(f):
 b=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ar',str(rate),'-ac','2','-']);return np.frombuffer(b,dtype='<f4').reshape(-1,2).copy()
schedule=json.loads((p/'voice_schedule.json').read_text(encoding='utf-8'));music=decode(p/'assets/music_extended.wav')[:count];points=[(0,.19)]
for name,st,d in schedule:points.extend([(max(0,st-.18),.19),(st,.075),(st+d,.075),(st+d+.3,.19)])
points.sort();times=np.arange(count)/rate;env=np.interp(times,[x[0] for x in points],[x[1] for x in points]);env*=np.minimum(1,times/.5)*np.minimum(1,(total-times)/2.8);mix=music*env[:,None]
for name,st,d in schedule:
 voice=decode(p/'assets'/f'{name}.mp3');voice=voice[:round(d*rate)];vtime=np.arange(len(voice))/rate;fade=np.minimum(1,vtime/.03)*np.minimum(1,np.maximum(0,d-vtime)/.03);voice*=.794*fade[:,None];start=round(st*rate);end=min(count,start+len(voice));mix[start:end]+=voice[:end-start]
peak=float(abs(mix).max());assert peak<1
out=p/'audio_mix_reference.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','pcm_s16le',str(out)],input=mix.astype('<f4').tobytes(),check=True)
(p/'audio_measurements.json').write_text(json.dumps({'duration':total,'peak_linear':peak,'peak_dbfs':20*float(np.log10(peak)),'reference':'Mirrors source schedule and linear music gain envelopes. Not a HyperFrames-rendered output; no subjective listening claimed.'},indent=2),encoding='utf-8');print('Reference mix peak',20*np.log10(peak))
