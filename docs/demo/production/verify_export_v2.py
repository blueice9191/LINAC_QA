from pathlib import Path
import subprocess,json,hashlib
from PIL import Image,ImageDraw
p=Path('output/demo_video/recordings/edit/preview_v1');f=p/'QA_Platform_Demo_v2.mp4';out=p/'export_v2_verification';out.mkdir(exist_ok=True)
i=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate,nb_read_frames,sample_rate,channels','-of','json',str(f)]));v=next(x for x in i['streams'] if x['codec_type']=='video');assert (v['width'],v['height'],v['avg_frame_rate'])==(1920,1080,'30/1');assert int(v['nb_read_frames'])==4500;assert abs(float(i['format']['duration'])-150)<.15;assert any(x['codec_type']=='audio' for x in i['streams'])
subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],check=True)
times=[.1,1.5,28,66,105,127.5,130,134,137.5,138.5,140,142.5,144,148,149.8];c=Image.new('RGB',(1600,1200),'#19191c');draw=ImageDraw.Draw(c)
for k,t in enumerate(times):
 image=out/f'frame_{t}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(f),'-frames:v','1',str(image)],check=True);im=Image.open(image);im.thumbnail((400,225));x=k%4*400;y=k//4*240;c.paste(im,(x,y+15));draw.text((x+5,y),str(t)+'s',fill='white')
c.save(out/'contact.jpg');(out/'verification.json').write_text(json.dumps({'file':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'metadata':i,'full_decode':True,'visual_sample_times':times},indent=2),encoding='utf-8');print(json.dumps(i))
