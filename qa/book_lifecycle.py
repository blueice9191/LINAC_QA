"""Scoped, revision-checked book folder rename and confirmed whole-tree deletion."""
from pathlib import Path,PurePosixPath
from hashlib import sha256
import json,uuid
from django.conf import settings
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import connection,transaction
from .models import QABook,Machine,TemplateWorkspace,WorkbookQARecord,WorkbookTemplateVersion,WorkbookTemplate,SavedReportSource
from .book_services import validate_book_label
from .book_storage import assert_closed
from .workbook_services import authorize_machine,private_path
from .deletion_services import FileJournal,affected_reports,_purge_reports,_purge_record
from .services import audit


def authorize_book(user,book,delete=False):
    authorize_machine(user,book.machine)
    if not user.is_superuser and book.created_by_id!=user.pk:raise PermissionDenied('Only the book creator or an administrator may manage this book.')
    if delete and not user.is_superuser and book.runs.exclude(editor=user).exists():raise PermissionDenied('An administrator must delete a book containing QA created by another user.')


def inventory(folder):
    folder=Path(folder)
    if not folder.exists():return []
    if not folder.is_dir() or folder.is_symlink() or folder.is_junction():raise ValidationError('The book folder must be a normal managed directory.')
    root=folder.resolve();items=[]
    for path in sorted(folder.rglob('*')):
        if path.is_symlink() or path.is_junction() or not path.resolve().is_relative_to(root):raise ValidationError('Book operations cannot follow linked folders or files.')
        entry={'path':path.relative_to(folder).as_posix(),'dir':path.is_dir()}
        if path.is_file():
            value=path.stat();entry.update(size=value.st_size,mtime_ns=value.st_mtime_ns)
        elif not path.is_dir():raise ValidationError('Unsupported file in book folder.')
        items.append(entry)
    return items


def validate_mapping(book,records):
    workspace=TemplateWorkspace.objects.filter(machine_id=book.machine_id).first()
    if not workspace or PurePosixPath(book.relative_folder).parent!=PurePosixPath(workspace.relative_folder):raise ValidationError('This book folder mapping needs administrator review.')
    root=private_path(book.relative_folder)
    for record in records:
        if record.working_path and not private_path(record.working_path).is_relative_to(root):raise ValidationError('A QA file is outside this book folder. Review before changing the book.')
    return root


def deletion_preview(book):
    records=list(book.runs.select_related('machine__site','editor').order_by('pk'));root=validate_mapping(book,records);files=inventory(root)
    reports={r.pk:r for record in records for r in affected_reports(record)}
    value={'book':book.pk,'revision':book.revision,'folder':book.relative_folder,'runs':[(r.pk,r.revision) for r in records],'reports':sorted(reports),'files':files}
    token=sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
    return {'records':records,'reports':list(reports.values()),'files':files,'file_count':sum(not f['dir'] for f in files),'directory_count':sum(f['dir'] for f in files),'token':token}


def rename_book(user,pk,*,label,revision):
    label=validate_book_label(label);source=None;destination=None;temporary=None;moved=False;created=False;manifest=None
    try:
        with transaction.atomic():
            initial=QABook.objects.filter(pk=pk).first()
            if not initial:raise ValidationError('This book no longer exists. Reload QA.')
            Machine.objects.select_for_update().get(pk=initial.machine_id)
            book=QABook.objects.select_for_update(of=('self',)).select_related('machine__site').filter(pk=pk).first()
            if not book:raise ValidationError('This book no longer exists. Reload QA.')
            authorize_book(user,book)
            if book.revision!=revision:raise ValidationError('This book changed. Reload before editing it.')
            if QABook.objects.filter(machine=book.machine,label__iexact=label).exclude(pk=pk).exists():raise ValidationError('Another book uses this label. Choose a unique name.')
            if book.label==label:return book
            records=list(book.runs.select_for_update().order_by('pk'));source=validate_mapping(book,records)
            from .dicom_services import require_idle
            require_idle(records)
            entries=inventory(source)
            for item in entries:
                if not item['dir']:
                    try:assert_closed(source/item['path'])
                    except ValidationError as exc:raise ValidationError('Close all open files under this book before renaming it. No changes were applied.') from exc
            relative=(PurePosixPath(book.relative_folder).parent/label).as_posix();destination=private_path(relative)
            if destination.exists() and destination!=source:raise ValidationError('A folder with the new label already exists. Nothing was overwritten.')
            before={'label':book.label,'folder':book.relative_folder,'revision':book.revision}
            temporary=source.parent/('._book_rename_'+uuid.uuid4().hex)
            journal=Path(settings.BASE_DIR)/'.runtime'/'book-rename-journal';journal.mkdir(parents=True,exist_ok=True);manifest=journal/(uuid.uuid4().hex+'.json')
            manifest.write_text(json.dumps({'status':'prepared','book':pk,'old':str(source),'temporary':str(temporary),'new':str(destination)},indent=2),encoding='utf-8')
            if source.exists():
                try:
                    source.rename(temporary);moved=True
                    if destination.exists():raise ValidationError('The destination folder was created elsewhere. Reload and choose another label.')
                    temporary.rename(destination)
                except OSError as exc:raise ValidationError('Close all open files under this book before renaming it. No changes were applied.') from exc
                if inventory(destination)!=entries:raise ValidationError('Book contents changed during rename. Original locations will be restored.')
            else:
                if any(r.working_path for r in records):raise ValidationError('The book folder is missing. Restore it before renaming.')
                destination.mkdir();created=True
            for record in records:
                if record.working_path:
                    suffix=PurePosixPath(record.working_path).relative_to(PurePosixPath(book.relative_folder));record.working_path=(PurePosixPath(relative)/suffix).as_posix();record.revision+=1;record.save(update_fields=['working_path','revision'])
            book.label=label;book.relative_folder=relative;book.revision+=1;book.save(update_fields=['label','relative_folder','revision'])
            audit(user,'qa_book.renamed',f'qa-book:{pk}',before,{'label':label,'folder':relative,'revision':book.revision,'runs':[r.pk for r in records]},'User-requested folder rename; workbook contents unchanged.')
            if manifest:transaction.on_commit(lambda:manifest.write_text(json.dumps({'status':'committed','book':pk,'old':str(source),'new':str(destination)}),encoding='utf-8'),robust=True)
        return book
    except Exception:
        if moved:
            location=temporary if temporary.exists() else destination
            if location.exists():location.rename(source)
        if created and destination.exists():destination.rmdir()
        if manifest:manifest.write_text(json.dumps({'status':'rolled_back','book':pk,'old':str(source),'new':str(destination)}),encoding='utf-8')
        raise


def delete_book(user,pk,*,confirmed,token):
    journal=FileJournal();journal.context={'kind':'book_delete','book':pk};cleanup={'pending':True}
    try:
        with transaction.atomic():
            initial=QABook.objects.filter(pk=pk).first()
            if not initial:raise ValidationError('This book no longer exists. Reload QA.')
            Machine.objects.select_for_update().get(pk=initial.machine_id)
            book=QABook.objects.select_for_update(of=('self',)).select_related('machine__site').filter(pk=pk).first()
            if not book:raise ValidationError('This book no longer exists. Reload QA.')
            authorize_book(user,book,delete=True)
            from .dicom_services import require_idle
            require_idle(book.runs.all())
            preview=deletion_preview(book)
            if not confirmed or token!=preview['token']:raise ValidationError('Book contents or affected reports changed. Review and confirm deletion again.')
            root=private_path(book.relative_folder)
            for item in preview['files']:
                if not item['dir']:
                    try:assert_closed(root/item['path'])
                    except ValidationError as exc:raise ValidationError('Close all open files under this book before deleting it. No records were deleted.') from exc
            # Historical sources/templates must never be accidentally swept into a working-folder deletion.
            prefix=book.relative_folder+'/'
            if WorkbookTemplateVersion.objects.filter(relative_path__startswith=prefix).exists() or WorkbookTemplate.objects.filter(working_path__startswith=prefix).exists():raise ValidationError('A retained template is stored inside this book. Administrator review is required.')
            owned={r.pk for r in preview['records']}
            if SavedReportSource.objects.filter(relative_path__startswith=prefix).exclude(record_id__in=owned).exists():raise ValidationError('An unrelated report source is stored inside this book. Administrator review is required.')
            staged=journal.stage_tree(book.relative_folder)
            if staged and inventory(staged)!=preview['files']:raise ValidationError('Book files changed during deletion. Review again.')
            with connection.cursor() as cursor:cursor.execute("SELECT set_config('qa.history_purge','on',true)")
            _purge_reports(preview['reports'],journal)
            for record in preview['records']:_purge_record(user,record,journal,[r.pk for r in preview['reports']])
            audit(user,'qa_book.deleted',f'qa-book:{pk}',before={'label':book.label,'folder':book.relative_folder,'files':preview['file_count'],'runs':list(owned),'reports':[r.pk for r in preview['reports']]},reason='Confirmed permanent deletion of entire book folder and dependent QA/report evidence.')
            book.delete()
            with connection.cursor() as cursor:cursor.execute("SELECT set_config('qa.history_purge','off',true)")
            def finish():
                try:journal.finish();cleanup['pending']=False
                except Exception:
                    import logging
                    logging.getLogger(__name__).exception('Book removed; staged file cleanup requires retry: %s',journal.folder)
            transaction.on_commit(finish,robust=True)
        return cleanup
    except Exception:
        journal.restore();raise
