from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404,redirect,render
from django.utils import timezone
from .models import Machine,TrendReportSnapshot
from .workbook_extraction import current_catalog
from .workbook_trend_services import authorize_history_machine
from .workbook_trend_forms import TrendRangeForm
from .workbook_report_services import create_report,present_report


@login_required
def choose(request,machine_id):
    machine=get_object_or_404(Machine.objects.select_related('site'),pk=machine_id)
    authorize_history_machine(request.user,machine)
    today=timezone.localdate()
    form=TrendRangeForm(request.POST if request.method=='POST' else None,groups=current_catalog()['groups'],
        initial={'from_month':f'{today.year}-01','to_month':today.strftime('%Y-%m'),'sections':['monthly.D1.electron_flatness_symmetry']})
    if request.method=='POST' and form.is_valid():
        try:
            report=create_report(request.user,machine_id=machine.pk,**form.cleaned_data)
            return redirect('workbook_trend_report',pk=report.pk)
        except ValidationError as exc:form.add_error(None,exc)
    return render(request,'qa/workbook_trend_choose.html',{'machine':machine,'form':form,
        'reports':TrendReportSnapshot.objects.filter(machine=machine).select_related('created_by').order_by('-pk')[:10]})


@login_required
def report(request,pk):
    saved=get_object_or_404(TrendReportSnapshot.objects.select_related('machine__site','created_by'),pk=pk)
    authorize_history_machine(request.user,saved.machine)
    return render(request,'qa/workbook_trend_report.html',{'report':saved,'payload':saved.payload,'groups':present_report(saved.payload)})
