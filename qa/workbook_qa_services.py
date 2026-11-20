"""Monthly workbook runs; Excel remains the measurement/calculation workspace."""
from datetime import date
from hashlib import sha256
from pathlib import Path
import uuid
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from .models import Machine, WorkbookTemplate, WorkbookTemplateVersion, WorkbookQARecord, WorkbookQARevision
from .services import audit, require_machine
from .workbook_services import authorize_machine, authorize_template, ensure_workspace, private_path, read_version, validate_workbook


def authorize_run(user,record,write=False):
    require_machine(user,record.machine)
    if not user.is_superuser and not record.machine.site.members.filter(pk=user.pk).exists():
        raise PermissionDenied('This site is not assigned to you.')
    if write:
        authorize_machine(user,record.machine)
        if record.editor_id!=user.pk and not user.is_superuser:
            raise PermissionDenied('Only the primary editor can upload revisions.')


def save_file(user,record,data,filename,reason,previous=None,excel_saved=False):
    validate_workbook(data,filename)
    folder=ensure_workspace(record.machine).relative_folder
    relative=f'{folder}/qa/monthly/{record.period:%Y-%m}/run-{record.pk}/{uuid.uuid4().hex}.xlsx'
    destination=private_path(relative);destination.parent.mkdir(parents=True,exist_ok=True)
    temporary=destination.with_suffix('.writing')
    try:
        temporary.write_bytes(data);temporary.replace(destination)
        version=WorkbookQARevision.objects.create(record=record,number=previous.number+1 if previous else 1,
            previous=previous,relative_path=relative,sha256=sha256(data).hexdigest(),size=len(data),
            original_filename=Path(filename.replace('\\','/')).name[:200],returned=previous is not None,
            excel_saved=excel_saved,reason=reason,created_by=user)
        return version,destination
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:temporary.unlink(missing_ok=True)


def start_workbook(user,*,machine_id,source_id,period,run_date,label):
    written=None
    try:
        with transaction.atomic():
            machine=Machine.objects.select_for_update().select_related('site').get(pk=machine_id)
            authorize_machine(user,machine)
            source=WorkbookTemplateVersion.objects.select_related('template__machine__site').get(pk=source_id)
            # Lock the master so concurrent retirement/upload cannot change the selection silently.
            template=WorkbookTemplate.objects.select_for_update(of=('self',)).get(pk=source.template_id)
            source.template=template
            authorize_template(user,template)
            if template.machine_id!=machine.pk or template.frequency!='monthly':
                raise ValidationError('Choose this linac’s monthly template.')
            if template.versions.order_by('-number').first().pk!=source.pk:
                raise ValidationError('The selected template changed. Reload and select its latest version.')
            if not isinstance(period,date) or not isinstance(run_date,date):raise ValidationError('Choose a QA month and run date.')
            period=period.replace(day=1)
            if (run_date.year,run_date.month)!=(period.year,period.month):raise ValidationError('Run date must be within the selected QA month.')
            label=label.strip()
            if not label or len(label)>160:raise ValidationError('Enter a run label of up to 160 characters.')
            record=WorkbookQARecord.objects.create(machine=machine,period=period,run_date=run_date,label=label,editor=user,source_version=source)
            version,written=save_file(user,record,read_version(source),source.original_filename,'Initial exact linac-master copy; source measurements retained.')
            audit(user,'workbook_qa.created',f'workbook-qa:{record.pk}',after={
                'machine':machine.pk,'period':period.isoformat(),'run_date':run_date.isoformat(),'label':label,
                'source_version':source.pk,'editor':user.pk,'file_revision':version.pk,'sha256':version.sha256})
            return record
    except Exception:
        if written:written.unlink(missing_ok=True)
        raise


def upload_workbook(user,*,record_id,revision,data,filename,reason,excel_saved):
    written=None
    try:
        with transaction.atomic():
            record=WorkbookQARecord.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=record_id)
            authorize_run(user,record,write=True)
            if revision!=record.revision:raise ValidationError('This QA run changed in another tab. Reload before uploading.')
            reason=reason.strip()
            if not reason:raise ValidationError('Enter a reason / change note.')
            if not excel_saved:raise ValidationError('Confirm that this workbook was recalculated and saved in desktop Excel.')
            previous=record.file_versions.order_by('-number').first()
            version,written=save_file(user,record,data,filename,reason,previous,excel_saved=True)
            before={'revision':record.revision,'file_revision':previous.pk}
            record.revision+=1;record.save(update_fields=['revision','updated_at'])
            audit(user,'workbook_qa.uploaded',f'workbook-qa:{record.pk}',before,
                {'revision':record.revision,'file_revision':version.pk,'sha256':version.sha256,'excel_saved':True},reason)
            return record
    except Exception:
        if written:written.unlink(missing_ok=True)
        raise
