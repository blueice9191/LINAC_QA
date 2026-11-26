"""Local-only, scoped orchestration; PyLinac stays outside Django's environment."""
import json,os,subprocess,uuid
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from django import forms
from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .dicom_options import CHOICES,DEFAULTS
from .models import Machine,WorkbookQARecord,DicomAnalysis
from .services import audit
from .workbook_services import private_path
from .workbook_qa_services import authorize_run,check_local_open

class AnalysisForm(forms.Form):
    revision=forms.IntegerField(widget=forms.HiddenInput)
    folder_token=forms.CharField(widget=forms.HiddenInput,error_messages={'required':'Choose an available image folder before starting analysis.'})
    folder=forms.CharField(label='DICOM image folder',max_length=1000,widget=forms.TextInput(attrs={'readonly':True,'data-dicom-location':'','placeholder':'Choose an image folder'}))
    mlc=forms.ChoiceField(label='MLC type',choices=[('','Choose MLC type')]+CHOICES['mlc'])
    mv=forms.ChoiceField(label='MV phantom',choices=CHOICES['mv'])
    kv=forms.ChoiceField(label='kV phantom',choices=CHOICES['kv'])
    light=forms.ChoiceField(label='Light vs. Radiation phantom',choices=CHOICES['light'])
    cbct=forms.ChoiceField(label='CBCT phantom',choices=CHOICES['cbct'])

def defaults(machine):return dict(DEFAULTS,mlc=machine.mlc_type if machine.mlc_type in dict(CHOICES['mlc']) else '')|{k:v for k,v in machine.dicom_defaults.items() if k in CHOICES and v in dict(CHOICES[k])}

def folder_token(user,record,path):return signing.dumps({'user':user.pk,'run':record.pk,'path':str(Path(path).resolve())},salt='dicom-folder')

def selected_folder(user,record,token):
    try:value=signing.loads(token,salt='dicom-folder',max_age=3600)
    except signing.BadSignature as exc:raise ValidationError('Choose the image folder again; its selection expired.') from exc
    if value.get('user')!=user.pk or value.get('run')!=record.pk:raise ValidationError('Folder selection belongs to another QA or user.')
    path=Path(value['path'])
    if not path.is_dir() or path.is_symlink() or path.is_junction():raise ValidationError('Choose an available normal image folder.')
    return path.resolve()

def paths(job):
    if not job.record.working_path:raise ValidationError('This QA has no working spreadsheet folder.')
    parent=private_path(job.record.working_path).parent
    return parent/f'DICOM_{job.pk.hex}',parent/f'DICOM_Report_{job.pk.hex}.pdf'

def refresh(job):
    if job.state!='running':return job
    folder,pdf=paths(job);status=folder/'status.json'
    if status.exists():
        try:value=json.loads(status.read_text(encoding='utf-8'))
        except (ValueError,OSError):return job
    elif timezone.now()-job.created_at>timedelta(minutes=16):value={'state':'failed','error':'Worker stopped or exceeded its time limit. Start a new analysis.'}
    else:return job
    with transaction.atomic():
        current=DicomAnalysis.objects.select_for_update().get(pk=job.pk)
        if current.state!='running':return current
        summary=value.get('summary',{})
        if value.get('state')=='complete' and pdf.is_file() and sha256(pdf.read_bytes()).hexdigest()==summary.get('pdf_sha256'):
            current.state='complete';current.pdf_sha256=summary['pdf_sha256'];current.summary=summary
        else:current.state='failed';current.summary={'error':value.get('error','The report was not completed or its integrity check failed.')}
        current.finished_at=timezone.now();current.save(update_fields=['state','summary','pdf_sha256','finished_at'])
        audit(current.created_by,'dicom.analysis_'+current.state,f'dicom:{current.pk}',after={'qa':current.record_id,'configuration':current.configuration,'summary':current.summary})
        return current

def require_idle(records):
    for job in DicomAnalysis.objects.filter(record__in=records,state='running').select_related('record'):
        if refresh(job).state=='running':raise ValidationError('DICOM analysis is running. Wait for it to finish before renaming or deleting this QA/book.')

def launch(job):
    folder,pdf=paths(job)
    python=Path(getattr(settings,'DICOM_PYTHON',settings.BASE_DIR/'.runtime/pylinac-py313/Scripts/python.exe'))
    if not python.is_file():raise ValidationError('The isolated PyLinac environment is unavailable.')
    config={'source':job.source_folder,'artifacts':str(folder),'pdf':str(pdf),'options':job.configuration,'created':timezone.localtime(job.created_at).isoformat(),'label':f'{job.record.machine.site.name} / {job.record.machine.name} | {job.record.frequency.title()} QA {job.record.period:%Y-%m} | {job.record.label}'}
    (folder/'configuration.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
    with (folder/'worker.log').open('wb') as log:
        subprocess.Popen([str(python),str(settings.BASE_DIR/'scripts/dicom_worker.py'),str(folder/'configuration.json')],cwd=settings.BASE_DIR,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

def start(user,record,data,remote_address):
    check_local_open(remote_address)
    path=selected_folder(user,record,data['folder_token'])
    folder=None
    try:
        with transaction.atomic():
            machine=Machine.objects.select_for_update().select_related('site').get(pk=record.machine_id)
            record=WorkbookQARecord.objects.select_for_update().select_related('machine__site').get(pk=record.pk)
            authorize_run(user,record,write=True)
            if machine.revision!=data['revision']:raise ValidationError('Linac settings changed. Reload the dialog before proceeding.')
            if not record.working_path or not private_path(record.working_path).is_file():raise ValidationError('The working QA spreadsheet is unavailable.')
            require_idle(WorkbookQARecord.objects.filter(machine=machine))
            options={k:data[k] for k in CHOICES}
            if any(v not in dict(CHOICES[k]) for k,v in options.items()):raise ValidationError('Invalid analysis configuration.')
            before=machine.dicom_defaults;machine.dicom_defaults=options;machine.revision+=1;machine.save(update_fields=['dicom_defaults','revision'])
            job=DicomAnalysis.objects.create(record=record,created_by=user,configuration=options,source_folder=str(path))
            folder,pdf=paths(job);folder.mkdir()
            audit(user,'linac.dicom_defaults',f'machine:{machine.pk}',before,options)
            audit(user,'dicom.analysis_started',f'dicom:{job.pk}',after={'qa':record.pk,'source_folder':str(path),'configuration':options})
            def dispatch():
                try:launch(job)
                except Exception:
                    (folder/'status.json').write_text(json.dumps({'state':'failed','error':'Analysis worker could not start. Check the isolated PyLinac installation.'}),encoding='utf-8')
                    refresh(job)
            transaction.on_commit(dispatch)
        return job
    except Exception:
        if folder and folder.exists():
            try:folder.rmdir()
            except OSError:pass
        raise

def report_file(user,job,remote_address=None):
    authorize_run(user,job.record,write=True);job=refresh(job)
    if job.state!='complete':raise ValidationError('The PDF is not ready.')
    folder,pdf=paths(job)
    if not pdf.is_file() or sha256(pdf.read_bytes()).hexdigest()!=job.pdf_sha256:raise ValidationError('The PDF is missing or changed. Generate a new analysis.')
    if remote_address is not None:
        check_local_open(remote_address)
        try:os.startfile(str(pdf))
        except OSError as exc:raise ValidationError('Windows could not open the PDF. Use Download PDF instead.') from exc
        audit(user,'dicom.pdf_opened',f'dicom:{job.pk}',after={'sha256':job.pdf_sha256})
    return pdf
