from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404,render,redirect
from django.views.decorators.http import require_http_methods
from .models import WorkbookTemplate
from .tracking_review import review_template,confirm_tracking
from .workbook_views import workspace_url


class TrackingForm(forms.Form):
    token=forms.CharField(widget=forms.HiddenInput)
    reason=forms.CharField(max_length=1000,widget=forms.Textarea(attrs={'rows':2}))
    confirm=forms.BooleanField(label='I reviewed the selected tracking fields. Apply only to future QA copies.')


@login_required
@require_http_methods(['GET','POST'])
def review(request,pk):
    template=get_object_or_404(WorkbookTemplate.objects.select_related('machine__site'),pk=pk)
    cancel=workspace_url(site=template.machine.site_id if template.machine_id else None,linac=template.machine_id,template=pk)
    try:context=review_template(request.user,pk)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect(cancel)
    form=TrackingForm(request.POST if request.method=='POST' else None,initial={'token':context['token']})
    if request.method=='POST':
        selected=set(request.POST.getlist('selected'))
        for group in context['groups']:
            for row in group['rows']:row['active']=row['name'] in selected or row['pinned']
        if form.is_valid():
            try:
                result=confirm_tracking(request.user,pk,form.cleaned_data['token'],selected,form.cleaned_data['reason'],form.cleaned_data['confirm'])
                messages.success(request,'Tracking items updated in a new template revision. Existing QA workbooks and reports were not changed. Use Open to edit the replacement master.')
                return redirect(workspace_url(site=result.machine.site_id,linac=result.machine_id,template=result.pk))
            except ValidationError as exc:form.add_error(None,exc)
    context.update(form=form,cancel_url=cancel)
    return render(request,'qa/tracking_review.html',context)
