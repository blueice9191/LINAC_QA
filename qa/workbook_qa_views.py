from io import BytesIO
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import OuterRef, Subquery
from django.http import FileResponse
from django.urls import reverse
from django.shortcuts import get_object_or_404,redirect,render
from django.utils import timezone
from django.views.decorators.http import require_GET,require_POST
from .models import Machine,WorkbookTemplate,WorkbookTemplateVersion,WorkbookQARecord,LegacyWorkbookArchive
from .workbook_services import authorize_machine,folder_component,read_version
from .workbook_qa_forms import StartWorkbookForm
from .workbook_qa_services import authorize_run,start_workbook


def qa_sources(machine):
    latest=WorkbookTemplateVersion.objects.filter(template=OuterRef('pk')).order_by('-number').values('pk')[:1]
    masters=WorkbookTemplate.objects.filter(machine=machine,is_deleted=False,is_active=True).annotate(latest=Subquery(latest))
    return WorkbookTemplateVersion.objects.filter(pk__in=masters.values('latest')).select_related('template').order_by('template__name','pk')


@login_required
def new_run(request,machine_id):
    from .workbook_qa_services import require_regular
    require_regular(request.user)
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    authorize_machine(request.user,machine)
    sources=qa_sources(machine);today=timezone.localdate();created=None
    if request.GET.get('created'):
        created=get_object_or_404(WorkbookQARecord,machine=machine,pk=request.GET['created'],editor=request.user)
    form=StartWorkbookForm(request.POST if request.method=='POST' else None,sources=sources,
        initial={'run_date':today,'label':today.strftime('%B %d, %Y'),'source':sources.first()})
    if request.method=='POST' and form.is_valid():
        data=form.cleaned_data
        try:
            record=start_workbook(request.user,machine_id=machine.pk,source_id=data['source'].pk,
                run_date=data['run_date'],label=data['label'])
            messages.success(request,'QA spreadsheet created. Click Open to work in Excel, then save in Excel.')
            return redirect(reverse('new_workbook_qa',args=[machine.pk])+f'?created={record.pk}')
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/workbook_qa_new.html',{'machine':machine,'form':form,'has_sources':sources.exists(),'created':created})


@login_required
@require_POST
def open_file(request,pk):
    from .workbook_qa_services import open_workbook
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    try:
        open_workbook(request.user,record,request.META.get('REMOTE_ADDR',''))
        messages.success(request,'Opened in desktop Excel. Save the spreadsheet in Excel when finished.')
    except ValidationError as exc:messages.error(request,'; '.join(exc.messages))
    return redirect(reverse('dashboard')+f'?linac={record.machine_id}&book={record.book_id}')


@login_required
@require_GET
def download(request,pk):
    archive=get_object_or_404(LegacyWorkbookArchive.objects.select_related('record__machine__site'),kind='revision',legacy_id=pk)
    from types import SimpleNamespace
    version=SimpleNamespace(**archive.data,record=archive.record)
    authorize_run(request.user,version.record)
    try:data=read_version(version)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect('dashboard')
    response=FileResponse(BytesIO(data),as_attachment=True,
        filename=f'{version.record.period:%Y-%m}_{folder_component(version.record.label)}_v{version.number}.xlsx',
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Cache-Control']='private, no-store';response['X-Content-Type-Options']='nosniff'
    return response


@login_required
def delete(request,pk):
    from django.core.exceptions import PermissionDenied
    from .deletion_services import affected_reports,deletion_token,delete_qa
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    authorize_run(request.user,record)
    if not request.user.is_superuser and record.editor_id!=request.user.pk:raise PermissionDenied('Delete only your own QA spreadsheets.')
    affected=affected_reports(record);token=deletion_token(record,affected)
    if request.method=='POST':
        try:
            delete_qa(request.user,pk,confirmed=request.POST.get('confirm')=='on',token=request.POST.get('token',''))
            messages.success(request,'QA spreadsheet and dependent reports/sources deleted.')
            return redirect(reverse('dashboard')+f'?linac={record.machine_id}&book={record.book_id}')
        except ValidationError as exc:messages.error(request,'; '.join(exc.messages))
    return render(request,'qa/confirm_data_delete.html',{'object_label':record.label,'affected':affected,'dicom_count':record.dicom_analyses.count(),'token':token,'kind':'QA spreadsheet','cancel_url':reverse('dashboard')+f'?linac={record.machine_id}&book={record.book_id}'})


@login_required
@require_POST
def open_folder(request,pk):
    from .workbook_qa_services import open_workbook_folder
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    try:
        open_workbook_folder(request.user,record,request.META.get('REMOTE_ADDR',''))
        messages.success(request,'Opened QA folder in Windows File Explorer.')
    except ValidationError as exc:messages.error(request,'; '.join(exc.messages))
    return redirect(reverse('dashboard')+f'?linac={record.machine_id}&book={record.book_id}')
