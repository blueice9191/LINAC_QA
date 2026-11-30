"""Build approved decorative equation panels; source remains untouched."""
import argparse, hashlib, json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
PANELS={'divergence':[(0,195,290,188),(325,244,385,95)],'gradient':[(0,380,285,200),(325,420,385,94)],'curl':[(0,600,290,210),(295,559,410,269)],'laplacian':[(0,810,285,197),(290,876,420,94)],'wave':[(0,1022,285,178),(350,1064,360,94)]}
THEMES={'charcoal':(120,184,223),'silver':(56,106,148),'creme':(153,118,72)}
def build(source,panel):
 out=ROOT/'static/media/equations';out.mkdir(parents=True,exist_ok=True)
 evidence=ROOT/'output/equation_video/edit/animations'/panel;evidence.mkdir(parents=True,exist_ok=True)
 digest=hashlib.sha256(source.read_bytes()).hexdigest();boxes=PANELS[panel];h=max(b[3] for b in boxes)+16;h+=h%2
 dec=subprocess.Popen(['ffmpeg','-v','error','-i',str(source),'-vf','fps=24','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
 enc={};poster={};count=0
 for theme in THEMES:
  enc[theme]=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'720x{h}','-r','24','-i','-','-vf','scale=600:-2','-an','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','34','-auto-alt-ref','0','-threads','1','-deadline','good','-cpu-used','5',str(out/f'{panel}-{theme}.webm')],stdin=subprocess.PIPE)
 while True:
  raw=dec.stdout.read(720*1280*3)
  if not raw:break
  if len(raw)!=720*1280*3:raise RuntimeError('Partial frame')
  frame=np.frombuffer(raw,np.uint8).reshape(1280,720,3);alpha=np.zeros((h,720),np.float32)
  for k,(x,y,w,bh) in enumerate(boxes):
   crop=frame[y:y+bh,x:x+w];a=np.clip((crop.max(2).astype(float)-22)/175,0,1)*.84
   yy,xx=np.mgrid[:bh,:w];a*=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,bh-1-yy)).clip(0,6)/6
   top=(h-bh)//2;left=0 if k==0 else 300
   alpha[top:top+bh,left:left+w]=a
  for theme,color in THEMES.items():
   rgba=np.zeros((h,720,4),np.uint8);rgba[:,:,:3]=color;rgba[:,:,3]=(alpha*255).astype(np.uint8)
   enc[theme].stdin.write(rgba.tobytes())
   if count==72:Image.fromarray(rgba).resize((600,round(h*600/720/2)*2)).save(out/f'{panel}-{theme}.png')
  count+=1
 assert dec.wait()==0
 result={'panel':panel,'source_sha256':digest,'frames':count,'fps':24,'boxes':boxes,'themes':{}}
 for theme,p in enc.items():
  p.stdin.close();assert p.wait()==0
  file=out/f'{panel}-{theme}.webm';sample=evidence/f'{theme}.png'
  subprocess.run(['ffmpeg','-v','error','-y','-c:v','libvpx-vp9','-ss','3','-i',str(file),'-frames:v','1',str(sample)],check=True)
  a=np.array(Image.open(sample).convert('RGBA'))[:,:,3];assert a.min()==0 and a.max()>30
  subprocess.run(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',str(file),'-f','null','-'],check=True)
  result['themes'][theme]={'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'bytes':file.stat().st_size,'alpha_max':int(a.max())}
 assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
 (evidence/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--panel',choices=PANELS,required=True);a=p.parse_args();build(a.source,a.panel)

