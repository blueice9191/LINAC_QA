from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404,redirect,render
from django.utils import timezone
from .models import Machine,TrendReportSnapshot,LegacyWorkbookArchive,WorkbookTemplate
from .workbook_extraction import current_catalog,catalog_for_workbook
from .workbook_services import read_version
from .workbook_trend_services import authorize_history_machine
from .workbook_trend_forms import TrendRangeForm
from .workbook_report_services import create_report,present_report


def available_sections(machine):
    groups={};issues=[]
    mappings=LegacyWorkbookArchive.objects.filter(kind='import',record__machine=machine).order_by('legacy_id')
    for imported in mappings:
        mapping=LegacyWorkbookArchive.objects.get(kind='mapping',legacy_id=imported.data['mapping_id'])
        for group in mapping.data['catalog']['groups']:groups[group['group_id']]=group
    masters=WorkbookTemplate.objects.filter(machine=machine,frequency='monthly',is_deleted=False).prefetch_related('versions').order_by('pk')
    for master in masters:
        version=max(master.versions.all(),key=lambda v:v.number,default=None)
        if not version:continue
        try:
            for group in catalog_for_workbook(read_version(version))['groups']:
                if group.get('label_name') or group['group_id'] not in groups:groups[group['group_id']]=group
        except ValidationError:issues.append(f'{master.name}: workbook catalog is unavailable; retained import sections remain available.')
    if not groups and not masters.exists():groups={g['group_id']:g for g in current_catalog()['groups']}
    return list(groups.values()),issues


@login_required
def choose(request,machine_id):
    from .workbook_qa_services import require_regular
    require_regular(request.user)
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    authorize_history_machine(request.user,machine)
    today=timezone.localdate()
    groups,issues=available_sections(machine)
    default='monthly.D1.electron_flatness_symmetry' if any(g['group_id']=='monthly.D1.electron_flatness_symmetry' for g in groups) else groups[0]['group_id'] if groups else None
    form=TrendRangeForm(request.POST if request.method=='POST' else None,groups=groups,
        initial={'from_month':f'{today.year}-01','to_month':today.strftime('%Y-%m'),'sections':[default] if default else []})
    if request.method=='POST' and form.is_valid():
        try:
            report=create_report(request.user,machine_id=machine.pk,**form.cleaned_data)
            return redirect('workbook_trend_report',pk=report.pk)
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/workbook_trend_choose.html',{'machine':machine,'form':form,'catalog_issues':issues,
        'reports':TrendReportSnapshot.objects.filter(machine=machine).select_related('created_by').order_by('-pk')[:10]})


@login_required
def report(request,pk):
    saved=get_object_or_404(TrendReportSnapshot.objects.select_related('machine__site','created_by'),pk=pk)
    authorize_history_machine(request.user,saved.machine)
    return render(request,'qa/workbook_trend_report.html',{'report':saved,'payload':saved.payload,'groups':present_report(saved.payload)})


@login_required
def source_download(request,pk):
    from io import BytesIO
    from django.http import FileResponse,HttpResponse
    from .models import SavedReportSource
    saved=get_object_or_404(SavedReportSource.objects.select_related('record__machine__site'),pk=pk)
    authorize_history_machine(request.user,saved.record.machine)
    try:data=read_version(saved)
    except ValidationError:return HttpResponse('The retained source is unavailable or changed. Restore the verified backup.',status=409,content_type='text/plain')
    response=FileResponse(BytesIO(data),as_attachment=True,filename='QA_report_source.xlsx',content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Cache-Control']='private, no-store';response['X-Content-Type-Options']='nosniff'
    return response
