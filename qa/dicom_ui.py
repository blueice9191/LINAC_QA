"""Scoped local DICOM selection, analysis progress and PDF access."""
import json,os,subprocess,sys
from pathlib import Path
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse,FileResponse
from django.shortcuts import get_object_or_404,render,redirect
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST
from .models import Machine,WorkbookQARecord,DicomAnalysis
from . import dicom_services as service
from .workbook_services import authorize_machine
from .workbook_qa_services import authorize_run

PICKER = """import tkinter as tk,json,sys
from tkinter import filedialog
root=tk.Tk();root.withdraw();root.attributes('-topmost',True)
value=filedialog.askdirectory(parent=root,title='Choose DICOM image folder',initialdir=sys.argv[1],mustexist=True)
print(json.dumps(value));root.destroy()
"""

def choose_directory(initial):
    result=subprocess.run([sys.executable,'-c',PICKER,str(initial)],capture_output=True,text=True,encoding='utf-8',timeout=180,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if result.returncode: raise RuntimeError('Folder chooser unavailable.')
    value=json.loads(result.stdout)
    if value and not Path(value).is_dir():raise RuntimeError('Selected folder is unavailable.')
    return value

@login_required
@require_POST
def pick(request):
    if request.META.get('REMOTE_ADDR') not in {'127.0.0.1','::1'} or os.name!='nt':
        return JsonResponse({'error':'Folder browsing requires the local Windows hosting computer.'},status=400)
    initial=''
    for key in ("run","machine","site"):
        if request.POST.get(key) and not request.POST[key].isdecimal():
            return JsonResponse({"error":"Invalid folder context."},status=400)
    if request.POST.get('run'):
        record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=request.POST['run'])
        authorize_run(request.user,record,write=True);initial=record.machine.dicom_location
    elif request.POST.get('machine'):
        machine=get_object_or_404(Machine.objects.select_related('site'),pk=request.POST['machine'])
        authorize_machine(request.user,machine);initial=machine.dicom_location
    elif request.POST.get('site'):
        from .models import Site
        from .services import require_site
        require_site(request.user,get_object_or_404(Site,pk=request.POST['site']))
    else:raise PermissionDenied('Select a linac or site first.')
    fallback=Path(settings.WORKBOOK_TEMPLATE_ROOT)
    start=Path(initial) if initial else fallback
    if not start.is_dir():start=fallback
    try:
        value=choose_directory(start);result={'path':value}
        if value and request.POST.get('run'):result['token']=service.folder_token(request.user,record,value)
        return JsonResponse(result)
    except (RuntimeError,subprocess.TimeoutExpired,OSError,ValueError):
        return JsonResponse({'error':'Folder chooser unavailable or timed out. You can enter the folder path in Setting.'},status=400)

@login_required
def analysis(request,pk):
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    authorize_run(request.user,record,write=True)
    initial=service.defaults(record.machine)|{'revision':record.machine.revision,'folder':record.machine.dicom_location}
    if record.machine.dicom_location and Path(record.machine.dicom_location).is_dir():initial['folder_token']=service.folder_token(request.user,record,record.machine.dicom_location)
    form=service.AnalysisForm(request.POST if request.method=='POST' else None,initial=initial)
    if request.method=='POST' and form.is_valid():
        try:
            job=service.start(request.user,record,form.cleaned_data,request.META.get('REMOTE_ADDR'))
            return redirect(reverse('dicom_analysis',args=[pk])+'?job='+str(job.pk))
        except ValidationError as exc:form.add_error(None,exc)
    jobs=list(record.dicom_analyses.order_by('-created_at')[:20])
    for index,job in enumerate(jobs):jobs[index]=service.refresh(job)
    job=next((j for j in jobs if str(j.pk)==request.GET.get('job')),None)
    return render(request,'qa/dicom_analysis.html',{'run':record,'form':form,'jobs':jobs,'job':job})

def selected_job(request,pk):
    job=get_object_or_404(DicomAnalysis.objects.select_related('record__machine__site'),pk=pk)
    authorize_run(request.user,job.record,write=True)
    return job

@login_required
def status(request,pk):
    job=service.refresh(selected_job(request,pk));folder,pdf=service.paths(job);message=job.state
    if job.state=='running' and (folder/'progress.json').exists():
        try:message=json.loads((folder/'progress.json').read_text(encoding='utf-8'))['message']
        except (ValueError,OSError,KeyError):pass
    return JsonResponse({'state':job.state,'message':message,'summary':job.summary,'open':reverse('dicom_pdf_open',args=[job.pk])})

@login_required
@require_POST
def open_pdf(request,pk):
    try:service.report_file(request.user,selected_job(request,pk),request.META.get('REMOTE_ADDR'))
    except ValidationError as exc:return JsonResponse({'error':' '.join(exc.messages)},status=400)
    return JsonResponse({'opened':True})

@login_required
def download(request,pk):
    try:pdf=service.report_file(request.user,selected_job(request,pk))
    except ValidationError as exc:return JsonResponse({'error':' '.join(exc.messages)},status=400)
    return FileResponse(pdf.open('rb'),as_attachment=True,filename=pdf.name,content_type='application/pdf')
