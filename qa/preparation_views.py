from io import BytesIO
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import FileResponse
from django.shortcuts import get_object_or_404,redirect,render
from django.views.decorators.http import require_GET
from .models import PreparationSource,PreparedWorkbook
from .preparation_forms import MarkedUploadForm,PreparationReviewForm
from .preparation_services import upload_marked,authorize_preparation,generate_prepared
from .workbook_services import read_version,MAX_FILE_BYTES


@login_required
def upload(request):
    form=MarkedUploadForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        file=form.cleaned_data['workbook']
        try:
            source=upload_marked(request.user,file.read(MAX_FILE_BYTES+1),file.name)
            return redirect('preparation_review',pk=source.pk)
        except ValidationError as exc:form.add_error(None,exc)
    sources=PreparationSource.objects.all() if request.user.is_superuser else PreparationSource.objects.filter(created_by=request.user)
    return render(request,'qa/preparation_upload.html',{'form':form,'sources':sources.order_by('-pk')[:10]})


@login_required
def review(request,pk):
    source=get_object_or_404(PreparationSource,pk=pk);authorize_preparation(request.user,source)
    initial={};latest=source.outputs.order_by('-number').first()
    if latest:
        prior=latest.manifest['plan'];sections={s['label_name']:s for s in prior['sections']};fields={f['name']:f for f in prior['fields']}
        for i,section in enumerate(source.manifest['sections']):initial[f'section_{i}']=sections.get(section['label_name'],section)['label']
        for i,item in enumerate(source.manifest['fields']):
            if item['existing'] and not item.get('needs_review'):continue
            selected=fields.get(item['name']);field=(selected or item)['field']
            if not item['existing']:initial[f'include_{i}']=selected is not None
            initial[f'field_{i}']=field['label'];initial[f'role_{i}']=field['role'];initial[f'unit_{i}']=field.get('unit') or ''
    form=PreparationReviewForm(request.POST if request.method=='POST' else None,plan=source.manifest,initial=initial)
    if request.method=='POST' and form.is_valid():
        try:
            output=generate_prepared(request.user,source.pk,form.cleaned_data)
            return redirect('prepared_workbook',pk=output.pk)
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/preparation_review.html',{'source':source,'form':form,'outputs':source.outputs.order_by('-number')})


@login_required
@require_GET
def result(request,pk):
    output=get_object_or_404(PreparedWorkbook.objects.select_related('source'),pk=pk);authorize_preparation(request.user,output.source)
    return render(request,'qa/preparation_result.html',{'output':output,'plan':output.manifest['plan']})


@login_required
@require_GET
def download(request,pk):
    output=get_object_or_404(PreparedWorkbook.objects.select_related('source'),pk=pk);authorize_preparation(request.user,output.source)
    try:data=read_version(output)
    except ValidationError as exc:return render(request,'qa/preparation_result.html',{'output':output,'plan':output.manifest['plan'],'file_error':'; '.join(exc.messages)},status=409)
    response=FileResponse(BytesIO(data),as_attachment=True,filename=output.original_filename,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Cache-Control']='private, no-store';response['X-Content-Type-Options']='nosniff'
    return response


@login_required
def save_golden(request,pk):
    from django.core.exceptions import PermissionDenied
    from .workbook_forms import TemplateForm
    from .workbook_services import mutate_template,permitted_machines
    if not request.user.is_superuser:raise PermissionDenied('Only administrators can publish golden templates.')
    output=get_object_or_404(PreparedWorkbook.objects.select_related('source'),pk=pk)
    authorize_preparation(request.user,output.source)
    form=TemplateForm(request.POST if request.method=='POST' else None,action='add',machines=permitted_machines(request.user),
        initial={'name':output.original_filename.rsplit('.',1)[0],'frequency':'monthly','reason':'Publish prepared workbook as golden template.'})
    form.fields.pop('workbook')
    if request.method=='POST' and form.is_valid():
        try:
            mutate_template(request.user,'add',name=form.cleaned_data['name'],frequency=form.cleaned_data['frequency'],
                reason=form.cleaned_data['reason'],data=read_version(output),filename=output.original_filename)
            from django.contrib import messages
            messages.success(request,'Prepared workbook saved as golden template.')
            return redirect('templates')
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/preparation_publish.html',{'output':output,'form':form})
