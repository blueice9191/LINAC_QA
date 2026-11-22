"""Persistent, assignment-scoped QA collections and stable book folders."""
from django.core.exceptions import ValidationError
from django.db import transaction
from .models import Machine,QABook
from .workbook_services import authorize_machine,ensure_workspace,private_path,folder_component
from .services import audit


def validate_book_label(label):
    label=label.strip()
    if not label or len(label)>64 or folder_component(label)!=label:
        raise ValidationError('Use a book label up to 64 characters without Windows-reserved names or characters, trailing dots or spaces.')
    if label.casefold()=='linactemplates':raise ValidationError('This folder name is reserved for linac templates.')
    return label


def create_book(user,machine_id,label,*,existing=False):
    label=validate_book_label(label);written=None
    try:
        with transaction.atomic():
            machine=Machine.objects.select_for_update().select_related('site').get(pk=machine_id);authorize_machine(user,machine)
            found=QABook.objects.filter(machine=machine,label__iexact=label).first()
            if found:
                if existing:return found
                raise ValidationError('A book with this label already exists for this linac. Choose a different label.')
            relative=ensure_workspace(machine).relative_folder+'/'+label
            path=private_path(relative)
            if path.exists():raise ValidationError('A folder with this label already exists. Choose a different book label.')
            path.mkdir();written=path
            book=QABook.objects.create(machine=machine,label=label,relative_folder=relative,created_by=user)
            audit(user,'qa_book.created',f'qa-book:{book.pk}',after={'machine':machine.pk,'label':label,'folder':relative})
            return book
    except Exception:
        if written:
            try:written.rmdir()
            except OSError:pass
        raise
