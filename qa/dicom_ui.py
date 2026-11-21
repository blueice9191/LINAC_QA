"""Local-only folder selection, deliberately no DICOM reading or execution."""
import json,os,subprocess,sys
from pathlib import Path
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404,render
from django.views.decorators.http import require_POST
from .models import Machine,WorkbookQARecord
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
    try:return JsonResponse({'path':choose_directory(start)})
    except (RuntimeError,subprocess.TimeoutExpired,OSError,ValueError):
        return JsonResponse({'error':'Folder chooser unavailable or timed out. You can enter the folder path in Setting.'},status=400)

@login_required
def analysis(request,pk):
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    authorize_run(request.user,record,write=True)
    return render(request,'qa/dicom_analysis.html',{'run':record})
