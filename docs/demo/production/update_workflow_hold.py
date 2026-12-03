from pathlib import Path
import re,shutil,json
p=Path('output/demo_video/recordings/edit/preview_v1')
f=p/'index.html';s=f.read_text(encoding='utf-8');s=re.sub(r'<div class="draft">REVIEW 01</div>','',s);s=re.sub(r'\.draft\{[^}]*\}','',s)
removed=[]
for id in ['P11-v1','P11-v2','P11-label1','P11-label2']:
 pattern=r'<(video|div)\b(?=[^>]*\bid="'+re.escape(id)+r'")[^>]*>.*?</\1>'
 s,n=re.subn(pattern,'',s,flags=re.S);removed.append((id,n))
assert 'REVIEW 01' not in s;assert not any(f'id="{id}"' in s for id,_ in removed);f.write_text(s,encoding='utf-8')
f=p/'compositions/P11.html';s=f.read_text(encoding='utf-8');s=re.sub(r'(<img id="P11-diagram"[^>]*data-duration=")3(")',r'\g<1>11\2',s);assert 'id="P11-diagram" class="clip" data-start="0" data-duration="11"' in s;f.write_text(s,encoding='utf-8')
(p/'workflow_hold_change.json').write_text(json.dumps({'review_label_removed':True,'workflow_absolute_start':127,'workflow_absolute_end':138,'removed_clips':removed,'duration_unchanged':150,'narration_music_unchanged':True,'previous_export':'QA_Platform_Demo.mp4 is the earlier version until re-export.'},indent=2),encoding='utf-8')
print('Workflow holds 127–138s; review label removed; duration/audio unchanged.')
