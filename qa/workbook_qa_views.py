from io import BytesIO
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import OuterRef, Subquery
from django.http import FileResponse
from django.shortcuts import get_object_or_404,redirect,render
from django.utils import timezone
from django.views.decorators.http import require_GET,require_POST
from .models import Machine,WorkbookTemplate,WorkbookTemplateVersion,WorkbookQARecord,WorkbookQARevision,AuditEvent
from .workbook_services import authorize_machine,folder_component,read_version,MAX_FILE_BYTES
from .workbook_qa_forms import StartWorkbookForm,UploadWorkbookForm
from .workbook_qa_services import authorize_run,start_workbook,upload_workbook


def monthly_sources(machine):
    latest=WorkbookTemplateVersion.objects.filter(template=OuterRef('pk')).order_by('-number').values('pk')[:1]
    masters=WorkbookTemplate.objects.filter(machine=machine,frequency='monthly',is_deleted=False).annotate(latest=Subquery(latest))
    return WorkbookTemplateVersion.objects.filter(pk__in=masters.values('latest')).select_related('template').order_by('template__name','pk')


@login_required
def new_run(request,machine_id):
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    authorize_machine(request.user,machine)
    sources=monthly_sources(machine);today=timezone.localdate()
    form=StartWorkbookForm(request.POST if request.method=='POST' else None,sources=sources,
        initial={'period':today.strftime('%Y-%m'),'run_date':today,'label':today.strftime('%B %d, %Y'),'source':sources.first()})
    if request.method=='POST' and form.is_valid():
        data=form.cleaned_data
        try:
            record=start_workbook(request.user,machine_id=machine.pk,source_id=data['source'].pk,
                period=data['period'],run_date=data['run_date'],label=data['label'])
            messages.success(request,'Monthly QA workbook created. Source values are retained; review them in Excel before entering new QA.')
            return redirect('workbook_qa',pk=record.pk)
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/workbook_qa_new.html',{'machine':machine,'form':form,'has_sources':sources.exists()})


@login_required
def detail(request,pk):
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site','editor','source_version__template'),pk=pk)
    authorize_run(request.user,record)
    try:authorize_run(request.user,record,write=True);can_edit=True
    except PermissionDenied:can_edit=False
    form=UploadWorkbookForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,
        initial={'revision':record.revision}) if can_edit else None
    if request.method=='POST':
        authorize_run(request.user,record,write=True)
        if form.is_valid():
            data=form.cleaned_data;upload=data['workbook']
            try:
                upload_workbook(request.user,record_id=record.pk,revision=data['revision'],data=upload.read(MAX_FILE_BYTES+1),
                    filename=upload.name,reason=data['reason'],excel_saved=data['excel_saved'])
                messages.success(request,'Workbook revision saved. Earlier files are retained. Read named results to review this version.')
                return redirect('workbook_qa',pk=record.pk)
            except ValidationError as exc:form.add_error(None,exc)
    versions=record.file_versions.select_related('created_by').order_by('-number')
    latest=versions.first();imported=latest.imports.select_related('mapping').order_by('-pk').first() if latest else None
    completion=record.completions.select_related('imported__revision').order_by('-pk').first()
    from .workbook_trend_forms import CompletionForm
    completion_form=CompletionForm(prefix='completion',initial={'revision':record.revision,'imported':imported.pk}) if can_edit and imported and not (completion and completion.imported.revision_id==latest.pk) else None
    groups=[]
    if imported:
        for group in imported.mapping.catalog['groups']:
            context={key:imported.payload['fields'].get(ref.get('excel_name'),{}) for key,ref in group['report_context'].items() if isinstance(ref,dict)}
            groups.append({'label':group['display_label'],'context':context,'rows':[
                {'field':field,'result':imported.payload['fields'][field['excel_name']]} for field in group['members']]})
    return render(request,'qa/workbook_qa_detail.html',{'record':record,'versions':versions,'latest':latest,'form':form,'can_edit':can_edit,'imported':imported,'groups':groups,'completion':completion,'completion_form':completion_form,
        'events':AuditEvent.objects.filter(target=f'workbook-qa:{record.pk}').select_related('actor')})


@login_required
@require_POST
def read_results(request,pk):
    from .workbook_import_services import import_revision
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    authorize_run(request.user,record,write=True)
    try:
        version_id=int(request.POST.get('version','0'))
        import_revision(request.user,record_id=record.pk,version_id=version_id)
        messages.success(request,'Named saved results read. Review values and issues below; this does not complete the QA run.')
    except (ValueError,ValidationError) as exc:
        messages.error(request,'; '.join(exc.messages) if isinstance(exc,ValidationError) else 'Choose a saved workbook version.')
    return redirect('workbook_qa',pk=record.pk)


@login_required
@require_POST
def complete(request,pk):
    from .workbook_trend_forms import CompletionForm
    from .workbook_trend_services import complete_revision
    record=get_object_or_404(WorkbookQARecord.objects.select_related('machine__site'),pk=pk)
    authorize_run(request.user,record,write=True)
    form=CompletionForm(request.POST,prefix='completion')
    if form.is_valid():
        values=form.cleaned_data
        try:
            complete_revision(request.user,record_id=pk,revision=values['revision'],import_id=values['imported'],reason=values['reason'],acknowledged=values['acknowledged'])
            messages.success(request,'This revision is completed for monthly trends. Earlier sources remain retained; completion is not clinical PASS or locking.')
        except ValidationError as exc:messages.error(request,'; '.join(exc.messages))
    else:messages.error(request,'Review the results, confirm the acknowledgement and enter a completion note.')
    return redirect('workbook_qa',pk=pk)


@login_required
@require_GET
def download(request,pk):
    version=get_object_or_404(WorkbookQARevision.objects.select_related('record__machine__site'),pk=pk)
    authorize_run(request.user,version.record)
    try:data=read_version(version)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect('workbook_qa',pk=version.record_id)
    response=FileResponse(BytesIO(data),as_attachment=True,
        filename=f'{version.record.period:%Y-%m}_{folder_component(version.record.label)}_v{version.number}.xlsx',
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Cache-Control']='private, no-store';response['X-Content-Type-Options']='nosniff'
    return response
