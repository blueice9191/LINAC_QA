"""Rebuild selected intro scenes from the local approved segmentation exports.

Run with the isolated analysis Python (numpy/scipy/skimage/Pillow) and ffmpeg.
Source footage and intermediate frames stay in ignored output, not in Git.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.feature import canny

ROOT=Path(__file__).resolve().parents[2]
SOURCES={1:'scene_01_linac_head.mp4',2:'scene_02_wide_tilted_linac.mp4',3:'scene_03_under_gantry.mp4',4:'scene_04_treatment_room.mp4'}
THEMES={'charcoal':((120,184,223),.24),'silver':((56,106,148),.24),'creme':((153,118,72),.26)}

def build(scene):
    source=ROOT/'output/video_scenes/edit'/SOURCES[scene]
    out=source.parent/f'scene{scene}_sketch';out.mkdir(exist_ok=True)
    frames_dir=out/'alpha_frames';frames_dir.mkdir(exist_ok=True)
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-vf','scale=720:1280','-pix_fmt','gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,np.uint8).reshape(-1,1280,720)
    active=np.where(frames[len(frames)//2].mean(axis=1)>20)[0]
    top,bottom=int(active[0])+4,int(active[-1])-4
    for i,frame in enumerate(frames):
        edges=canny(frame.astype(np.float32)/255,sigma=1.6,low_threshold=.045,high_threshold=.115)
        labels,_=ndi.label(edges,np.ones((3,3)));keep=np.bincount(labels.ravel())>=10;keep[0]=False;edges=keep[labels]
        edges[:top]=False;edges[bottom:]=False;edges[:,:4]=False;edges[:,-4:]=False
        alpha=ndi.gaussian_filter(ndi.maximum_filter(edges.astype(np.float32),size=2),sigma=.5)
        alpha=np.clip(alpha*1.16,0,1);alpha[alpha<.035]=0
        Image.fromarray((alpha*255).astype(np.uint8)).save(frames_dir/f'{i:04}.png')
    result={'scene':scene,'source_sha256':digest,'frames':len(frames),'duration':len(frames)/30,'content_rows':[top,bottom],'themes':{}}
    for theme,(color,gain) in THEMES.items():
        target=ROOT/'static/media'/f'linac-intro-scene{scene}-{theme}.webm'
        command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','720x1280','-r','30','-i','-','-vf','scale=486:864','-an','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','30','-auto-alt-ref','0','-row-mt','1','-deadline','good','-cpu-used','3',str(target)]
        proc=subprocess.Popen(command,stdin=subprocess.PIPE)
        try:
            for i in range(len(frames)):
                rgba=np.zeros((1280,720,4),np.uint8);rgba[:,:,:3]=color
                rgba[:,:,3]=np.rint(np.array(Image.open(frames_dir/f'{i:04}.png')).astype(float)*gain).astype(np.uint8)
                proc.stdin.write(rgba.tobytes())
        finally:proc.stdin.close()
        if proc.wait():raise RuntimeError('Video encoder failed')
        decoded=out/f'{theme}_decoded.png'
        subprocess.run(['ffmpeg','-v','error','-y','-c:v','libvpx-vp9','-ss',str(len(frames)/60),'-i',str(target),'-frames:v','1','-pix_fmt','rgba','-update','1',str(decoded)],check=True)
        a=np.array(Image.open(decoded));assert a[:,:,3].min()==0 and 20<a[:,:,3].max()<110
        verify=subprocess.run(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',str(target),'-f','null','-'],capture_output=True,text=True)
        assert verify.returncode==0 and not verify.stderr,verify.stderr
        result['themes'][theme]={'rgb':color,'gain':gain,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size,'sample_alpha_max':int(a[:,:,3].max()),'transparent_fraction':float((a[:,:,3]==0).mean())}
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
    (out/'settings.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--scene',type=int,choices=SOURCES,required=True)
    build(parser.parse_args().scene)
