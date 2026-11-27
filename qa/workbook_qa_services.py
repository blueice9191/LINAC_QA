"""QA working files; Excel remains the measurement/calculation workspace."""
from datetime import date
from hashlib import sha256
import os
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from .models import Machine, WorkbookTemplate, WorkbookTemplateVersion, WorkbookQARecord
from .services import audit, require_machine
from .workbook_services import authorize_machine, authorize_template, ensure_workspace, private_path, read_version, validate_workbook


def authorize_run(user,record,write=False):
    require_machine(user,record.machine)
    if not user.is_superuser and not record.machine.site.members.filter(pk=user.pk).exists():
        raise PermissionDenied('This site is not assigned to you.')
    if write:
        authorize_machine(user,record.machine)
        if record.editor_id!=user.pk and not user.is_superuser:
            raise PermissionDenied('Only the primary editor can open this working spreadsheet.')


def require_regular(user):
    if user.is_superuser:raise PermissionDenied('Use your regular user account to access QA.')


def stable_working_bytes(record):
    path=private_path(record.working_path or '')
    try:
        before=path.stat()
        if before.st_size>25*1024*1024:raise ValidationError('Saved QA workbook exceeds 25 MB.')
        data=path.read_bytes();after=path.stat()
    except OSError as exc:raise ValidationError('Save and close the workbook in Excel, then try again.') from exc
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
        raise ValidationError('Excel is saving this workbook. Try again after saving finishes.')
    validate_workbook(data,path.name)
    return data,after


def start_workbook(user,*,machine_id,source_id,period=None,run_date,label,book_id=None,import_data=None):
    require_regular(user);written=None;folder=None;book_parent=None
    if import_data is not None:validate_workbook(import_data,'historical.xlsx')
    selected=WorkbookTemplateVersion.objects.select_related('template__machine__site').get(pk=source_id)
    authorize_template(user,selected.template)
    if not selected.template.is_active:raise ValidationError('This linac template is deactivated. Activate it before creating QA.')
    if selected.template.machine_id!=machine_id:raise ValidationError('Choose this linac’s template.')
    if selected.template.working_path:
        if selected.template.versions.order_by('-number').first().pk!=source_id:raise ValidationError('The template changed. Reload before creating QA.')
        # Saved-master capture is an independent versioned operation, retained even if subsequent QA creation fails.
        from .master_workbooks import master_working,stable_bytes
        if import_data is None:source_id=master_working(user,selected.template_id,snapshot=True)[2].pk
        elif sha256(stable_bytes(private_path(selected.template.working_path))).hexdigest()!=selected.sha256:
            raise ValidationError('The saved linac master changed. Upload again to review the current template.')
    try:
        with transaction.atomic():
            machine=Machine.objects.select_for_update().select_related('site').get(pk=machine_id)
            authorize_machine(user,machine)
            source=WorkbookTemplateVersion.objects.select_related('template__machine__site').get(pk=source_id)
            template=WorkbookTemplate.objects.select_for_update(of=('self',)).get(pk=source.template_id)
            authorize_template(user,template)
            if not template.is_active:raise ValidationError('This linac template is deactivated. Activate it before creating QA.')
            if template.machine_id!=machine.pk:raise ValidationError('Choose this linac’s template.')
            if template.versions.order_by('-number').first().pk!=source.pk:raise ValidationError('The template changed. Reload before creating QA.')
            if not isinstance(run_date,date):raise ValidationError('Choose a run date.')
            expected=run_date.replace(day=1,month=1 if template.frequency=='annual' else run_date.month)
            if period is not None and period.replace(day=1)!=expected:raise ValidationError('QA period must match the run date.')
            label=label.strip()
            if not label or len(label)>160:raise ValidationError('Enter a run label of up to 160 characters.')
            from .models import QABook
            from .book_services import create_book
            if book_id is None:book=create_book(user,machine.pk,str(expected.year),existing=True)
            else:
                book=QABook.objects.filter(pk=book_id,machine=machine).first()
                if not book:raise ValidationError('Choose a book belonging to this linac.')
            parent=book.relative_folder;book_parent=parent
            private_path(parent).mkdir(parents=True,exist_ok=True)
            stem=f'{template.frequency.title()}_{run_date:%Y_%m_%d}'
            filename=f'QA_{expected:%Y_%m}.xlsx' if import_data is not None else 'QA.xlsx'
            index=1
            while True:
                relative=parent+'/'+stem+(f'_No{index}' if index>1 else '')
                if WorkbookQARecord.objects.filter(working_path__istartswith=relative+'/').exists():index+=1;continue
                folder=private_path(relative)
                try:folder.mkdir();break
                except FileExistsError:index+=1
            relative+='/'+filename;written=private_path(relative)
            data=read_version(source) if import_data is None else import_data;written.write_bytes(data)
            record=WorkbookQARecord.objects.create(machine=machine,book=book,period=expected,run_date=run_date,label=label,editor=user,
                source_version=source,frequency=template.frequency,working_path=relative,
                initial_sha256=sha256(data).hexdigest(),initial_mtime_ns=written.stat().st_mtime_ns)
            audit(user,'workbook_qa.created',f'workbook-qa:{record.pk}',after={
                'machine':machine.pk,'book':book.pk,'period':expected.isoformat(),'run_date':run_date.isoformat(),'label':label,
                'source_version':source.pk,'editor':user.pk,'working_path':relative,'sha256':record.initial_sha256})
            return record
    except Exception:
        if written:written.unlink(missing_ok=True)
        if folder:
            try:folder.rmdir()
            except OSError:pass
        if book_parent:
            from .models import QABook
            if not QABook.objects.filter(relative_folder=book_parent).exists():
                try:private_path(book_parent).rmdir()
                except OSError:pass
        raise


def open_workbook(user,record,remote_address):
    authorize_run(user,record,write=True)
    if not record.working_path:raise ValidationError('This archived run has no working copy.')
    path=private_path(record.working_path)
    if path.suffix.lower()!='.xlsx' or not path.is_file():raise ValidationError('The working spreadsheet is unavailable.')
    launch_excel(path,remote_address)
    audit(user,'workbook_qa.opened',f'workbook-qa:{record.pk}',after={'working_path':record.working_path})


def check_local_open(remote_address):
    if not settings.LOCAL_EXCEL_OPEN or os.name!='nt' or remote_address not in {'127.0.0.1','::1'}:
        raise ValidationError('Direct Excel Open is available only on the Windows computer hosting this local prototype.')


def launch_excel(path,remote_address):
    check_local_open(remote_address)
    try:os.startfile(str(path))
    except OSError as exc:raise ValidationError('Excel could not open the file. Check that desktop Excel is installed and .xlsx files open with Excel.') from exc


def open_workbook_folder(user,record,remote_address):
    authorize_run(user,record,write=True)
    if not record.working_path:raise ValidationError('This archived run has no working folder.')
    path=private_path(record.working_path)
    if path.suffix.lower()!='.xlsx' or not path.is_file():raise ValidationError('The working spreadsheet folder is unavailable.')
    check_local_open(remote_address)
    try:os.startfile(str(path.parent))
    except OSError as exc:raise ValidationError('Windows could not open the QA folder.') from exc
    from .workbook_services import storage_relative
    audit(user,'workbook_qa.folder_opened',f'workbook-qa:{record.pk}',after={'working_folder':storage_relative(path.parent)})
