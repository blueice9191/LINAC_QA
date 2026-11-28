from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from .models import Machine
from .workbook_services import authorize_machine
from .workbook_qa_services import require_regular
from .workbook_qa_views import qa_sources
from .historical_forms import HistoricalUploadForm, HistoricalReviewForm
from .historical_imports import preview, batch_items, commit,cancel_preview

@login_required
@require_POST
def cancel(request,machine_id,batch):
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    try:
        result=cancel_preview(request.user,machine,batch)
        if result['pending_cleanup']:messages.warning(request,'Preview records discarded; physical file cleanup is pending. Close open files before retrying maintenance.')
        else:messages.success(request,f"Canceled import and deleted {result['removed']} unfinished preview upload(s). Completed imports were preserved.")
    except ValidationError as exc:messages.error(request,'; '.join(exc.messages))
    return redirect(reverse('dashboard')+f'?linac={machine.pk}')


@login_required
def upload(request, machine_id):
    require_regular(request.user)
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    authorize_machine(request.user,machine)
    sources=qa_sources(machine).filter(template__frequency='monthly')
    form=HistoricalUploadForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,sources=sources)
    if request.method=='POST' and form.is_valid():
        try:
            batch=preview(request.user,machine,form.cleaned_data['source'].pk,form.cleaned_data['files'])
            return redirect('historical_review',machine.pk,batch)
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/historical_import.html',{'machine':machine,'form':form,'has_sources':sources.exists()})


@login_required
def review(request,machine_id,batch):
    require_regular(request.user)
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    authorize_machine(request.user,machine)
    try:items=batch_items(request.user,machine,batch)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect('historical_upload',machine.pk)
    if any(i.record_id for i in items):
        messages.info(request,'This preview has already been imported.')
        return redirect(reverse('dashboard')+f'?linac={machine.pk}')
    form=HistoricalReviewForm(request.POST if request.method=='POST' else None,items=items)
    if request.method=='POST' and form.is_valid():
        try:
            records=commit(request.user,machine,batch,form.reviews,form.cleaned_data['confirmed'])
            messages.success(request,f'Imported {len(records)} monthly spreadsheet(s). Originals are retained; uncertain fields left blank were not named.')
            return redirect(reverse('dashboard')+f'?linac={machine.pk}&book={records[0].book_id}')
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/historical_import.html',{'machine':machine,'form':form,'review':True,'batch':batch,'has_sources':True})
