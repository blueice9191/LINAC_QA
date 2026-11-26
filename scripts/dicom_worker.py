"""Private worker entry point. Receives only a server-generated configuration file."""
import json,os,sys,threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['MPLCONFIGDIR']=str(ROOT/'.runtime/dicom-mpl')
from qa.dicom_engine import process,atomic_json

def main():
    config=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'));out=Path(config['artifacts'])
    def timeout():
        atomic_json(out/'status.json',{'state':'failed','error':'Analysis exceeded 15 minutes. Choose a smaller test folder.'});os._exit(124)
    timer=threading.Timer(900,timeout);timer.daemon=True;timer.start()
    try:
        def progress(text):atomic_json(out/'progress.json',{'message':text})
        summary=process(config,progress);atomic_json(out/'status.json',{'state':'complete','summary':summary})
    except Exception as exc:atomic_json(out/'status.json',{'state':'failed','error':type(exc).__name__+': '+str(exc)[:500]})
    finally:timer.cancel()

if __name__=='__main__':main()
