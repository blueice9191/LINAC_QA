from datetime import date
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import transaction
from django.db.models import OuterRef,Subquery
from .models import Machine,WorkbookQARecord,WorkbookImport,WorkbookCompletion
from .services import require_machine,audit
from .workbook_qa_services import authorize_run


def authorize_history_machine(user,machine):
    require_machine(user,machine)
    if not user.is_superuser and not machine.site.members.filter(pk=user.pk).exists():
        raise PermissionDenied('This site is not assigned to you.')


@transaction.atomic
def complete_revision(user,*,record_id,revision,import_id,reason,acknowledged):
    record=WorkbookQARecord.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=record_id)
    authorize_run(user,record,write=True)
    if record.revision!=revision:raise ValidationError('This run changed. Reload before completing it.')
    if not acknowledged or not reason.strip():raise ValidationError('Review the imported values/issues and enter a completion note.')
    imported=WorkbookImport.objects.select_related('revision').filter(pk=import_id,revision__record=record).first()
    latest=record.file_versions.order_by('-number').first()
    if not imported or imported.revision_id!=latest.pk or not latest.returned or not latest.excel_saved:
        raise ValidationError('Read results from the latest returned workbook before completing it.')
    if imported.payload.get('identity_mismatch'):raise ValidationError('Correct the workbook machine identity before completion, then upload/read results again.')
    if not any(v['state']=='ok' for v in imported.payload['fields'].values()):
        raise ValidationError('No registered saved values were read. Use the named monthly template and review missing fields.')
    previous=record.completions.order_by('-pk').first()
    if previous and previous.imported.revision.number>=latest.number:
        raise ValidationError('This workbook revision is already completed.')
    result=WorkbookCompletion.objects.create(record=record,imported=imported,previous=previous,reason=reason.strip(),created_by=user)
    before={'revision':record.revision,'completion':previous.pk if previous else None}
    record.revision+=1;record.save(update_fields=['revision','updated_at'])
    audit(user,'workbook_qa.completed',f'workbook-qa:{record.pk}',before,
        {'revision':record.revision,'completion':result.pk,'import':imported.pk,'file_revision':latest.pk},reason.strip())
    return result


def monthly_dataset(user,*,machine_id,from_month,to_month):
    machine=Machine.objects.select_related('site').get(pk=machine_id)
    authorize_history_machine(user,machine)
    if not isinstance(from_month,date) or not isinstance(to_month,date):raise ValidationError('Select a From month and To month.')
    lower=from_month.replace(day=1);upper=to_month.replace(day=1)
    if lower>upper:raise ValidationError('From month must be on or before To month.')
    latest=WorkbookCompletion.objects.filter(record=OuterRef('pk')).order_by('-pk').values('pk')[:1]
    selected=WorkbookQARecord.objects.filter(machine=machine,period__gte=lower,period__lte=upper).annotate(selected=Subquery(latest)).values('selected')
    completions=WorkbookCompletion.objects.filter(pk__in=selected).select_related('record__editor','record__source_version','imported__revision','imported__mapping','created_by').order_by('record__period','record__run_date','record_id')
    return machine,list(completions)
