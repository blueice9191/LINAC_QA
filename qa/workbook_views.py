from io import BytesIO
from urllib.parse import urlencode
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404, FileResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views.decorators.http import require_GET,require_POST
from .models import Site, WorkbookTemplate, WorkbookTemplateVersion
from .workbook_forms import TemplateForm
from .workbook_services import (permitted_machines, authorize_template, mutate_template, read_version,
                                 folder_component, MAX_FILE_BYTES,latest_version)


def workspace_url(**values):
    return reverse('templates')+('?' + urlencode({k:v for k,v in values.items() if v is not None}) if values else '')


def selected_id(request,key):
    raw=request.GET.get(key)
    if raw is None:return None
    try:return int(raw)
    except (ValueError,TypeError):raise Http404('Invalid selection.')


@login_required
def templates(request):
    machines=permitted_machines(request.user)
    sites=(Site.objects.all() if request.user.is_superuser else request.user.qa_sites.all()).filter(is_deleted=False).order_by('name','pk')
    site_id=selected_id(request,'site');machine_id=selected_id(request,'linac');template_id=selected_id(request,'template')
    site=sites.filter(pk=site_id).first() if site_id else sites.first()
    if site_id and not site:raise PermissionDenied('This site is not assigned to you.')
    linacs=machines.filter(site=site) if site else machines.none()
    machine=linacs.filter(pk=machine_id).first() if machine_id else linacs.first()
    if machine_id and not machine:raise PermissionDenied('This linac is not assigned to you at the selected site.')
    local=WorkbookTemplate.objects.filter(machine=machine,is_deleted=False).prefetch_related('versions').order_by('frequency','name','pk') if machine else WorkbookTemplate.objects.none()
    selected=local.filter(pk=template_id).first() if template_id else None
    if template_id and not selected:raise Http404('Select a template under this linac.')
    golden=WorkbookTemplate.objects.filter(machine__isnull=True,is_deleted=False).prefetch_related('versions').order_by('frequency','name','pk')
    action=request.GET.get('action');original=None;form=None
    if request.method=='POST' and not action:raise Http404('Choose a template action.')
    if action:
        if action not in {'add','edit','duplicate','inherit','delete'}:raise Http404('Unknown template action.')
        if action=='add':
            if not request.user.is_superuser:raise PermissionDenied()
            initial={'frequency':'monthly'}
        else:
            record_id=selected_id(request,'record')
            original=get_object_or_404(WorkbookTemplate.objects.select_related('machine__site'),pk=record_id)
            authorize_template(request.user,original,write=action!='inherit')
            if action=='inherit' and original.machine_id:raise PermissionDenied('Choose a golden template.')
            initial={'name':('Monthly template' if original.frequency=='monthly' else 'Annual template') if action=='inherit' else original.name+(' (copy)' if action=='duplicate' else ''),'revision':original.revision,'machine':machine.pk if machine else None}
        form=TemplateForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,
                          action=action,machines=machines,initial=initial)
        if request.method=='POST' and form.is_valid():
            d=form.cleaned_data;upload=d.get('workbook')
            try:
                result=mutate_template(request.user,action,template_id=original.pk if original else None,
                    machine_id=d['machine'].pk if d.get('machine') else None,revision=d.get('revision'),name=d.get('name',''),
                    frequency=d.get('frequency'),data=upload.read(MAX_FILE_BYTES+1) if upload else None,
                    filename=upload.name if upload else '',reason=d['reason'],confirmed=d.get('confirm',False))
                messages.success(request,'Template deleted from the active list; saved versions retained.' if action=='delete' else 'Template saved.' if action in {'add','edit'} else 'Independent workbook copy created.')
                return redirect(workspace_url(site=result.machine.site_id if result.machine_id else (site.pk if site else None),
                    linac=result.machine_id or (machine.pk if machine else None),template=result.pk if result.machine_id and not result.is_deleted else None))
            except ValidationError as exc:form.add_error(None,exc)
    def row(record):
        versions=list(record.versions.all());latest=max(versions,key=lambda v:v.number,default=None)
        return {'record':record,'version':latest,'versions':sorted(versions,key=lambda v:-v.number)}
    return render(request,'qa/workbook_templates.html',dict(sites=sites,site=site,linacs=linacs,machine=machine,
        golden=[row(t) for t in golden],local=[row(t) for t in local],selected=selected,selected_version=latest_version(selected) if selected else None,form=form,action=action,original=original,
        cancel_url=workspace_url(site=site.pk if site else None,linac=machine.pk if machine else None,template=selected.pk if selected else None),
        versions=original.versions.order_by('-number') if original else []))


@login_required
@require_GET
def download(request,pk):
    version=get_object_or_404(WorkbookTemplateVersion.objects.select_related('template__machine__site'),pk=pk)
    authorize_template(request.user,version.template)
    try:data=read_version(version)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect('templates')
    response=FileResponse(BytesIO(data),as_attachment=True,filename=folder_component(version.template.name)+f'_v{version.number}.xlsx',
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Cache-Control']='private, no-store';response['X-Content-Type-Options']='nosniff'
    return response


@login_required
@require_POST
def open_master(request,pk):
    from .master_workbooks import master_working
    from .workbook_qa_services import launch_excel
    try:
        from .workbook_qa_services import check_local_open
        check_local_open(request.META.get('REMOTE_ADDR',''))
        template,path,version=master_working(request.user,pk)
        launch_excel(path,request.META.get('REMOTE_ADDR',''))
        from .services import audit
        audit(request.user,'workbook_template.opened',f'workbook-template:{template.pk}',after={'working_path':template.working_path})
        messages.success(request,'Linac template opened. Save your changes in Excel; future QA copies use the saved master.')
    except ValidationError as exc:messages.error(request,'; '.join(exc.messages))
    return redirect(workspace_url(template=pk,site=request.POST.get('site'),linac=request.POST.get('linac')))


@login_required
@require_GET
def download_master(request,pk):
    from .master_workbooks import master_working,stable_bytes
    try:
        template=get_object_or_404(WorkbookTemplate.objects.select_related('machine__site'),pk=pk)
        authorize_template(request.user,template)
        if not template.machine_id:raise ValidationError('Choose a linac template.')
        from .workbook_services import private_path
        data=stable_bytes(private_path(template.working_path)) if template.working_path else read_version(latest_version(template))
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect('templates')
    response=FileResponse(BytesIO(data),as_attachment=True,filename=folder_component(template.name)+'.xlsx',content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Cache-Control']='private, no-store';response['X-Content-Type-Options']='nosniff'
    return response


@login_required
@require_POST
def activation(request,pk):
    from .workbook_services import set_template_active
    template=get_object_or_404(WorkbookTemplate.objects.select_related('machine__site'),pk=pk)
    if not template.machine_id:raise Http404('Choose a linac template.')
    authorize_template(request.user,template,write=True)
    try:
        if request.POST.get('active') not in {'on','off'}:raise ValidationError('Choose activate or deactivate.')
        set_template_active(request.user,pk,revision=int(request.POST.get('revision','0')),active=request.POST['active']=='on')
        messages.success(request,'Template activated.' if request.POST['active']=='on' else 'Template deactivated. Existing QA files are unchanged.')
    except (ValidationError,ValueError) as exc:messages.error(request,'; '.join(exc.messages) if isinstance(exc,ValidationError) else 'Invalid template revision.')
    return redirect(workspace_url(site=template.machine.site_id if template.machine_id else None,linac=template.machine_id,template=pk))
