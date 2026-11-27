"""Retry only confirmed, committed book deletions; never live book paths."""
import json,re
from pathlib import Path
from django.core.management.base import BaseCommand,CommandError
from qa.models import QABook,AuditEvent
from qa.workbook_services import private_path,storage_relative,storage_root
from qa.storage_cleanup import archive_root
from itertools import chain
from django.core.exceptions import ValidationError
from qa.deletion_services import FileJournal

class Command(BaseCommand):
    help='Retry staged file cleanup for books already deleted with a committed audit record.'
    def add_arguments(self,parser):parser.add_argument('--book',type=int)
    def handle(self,*args,**options):
        stages={private_path('_History/.deleting'),storage_root()/'_History/.deleting',archive_root()/'_History/.deleting'};done=0
        if any(p.is_symlink() or p.is_junction() for p in stages):raise CommandError('Linked cleanup staging root.')
        for manifest in chain.from_iterable(p.glob('*/manifest.json') for p in stages if p.exists()):
            if not re.fullmatch('[0-9a-f]{32}',manifest.parent.name):continue
            data=json.loads(manifest.read_text(encoding='utf-8'));context=data.get('context',{});pk=context.get('book')
            if context.get('kind')!='book_delete' or not isinstance(pk,int):continue
            if options['book'] is not None and pk!=options['book']:continue
            if QABook.objects.filter(pk=pk).exists() or not AuditEvent.objects.filter(action='qa_book.deleted',target=f'qa-book:{pk}').exists():
                self.stderr.write(f'Book {pk}: deletion not committed; no files removed.');continue
            folder=manifest.parent.resolve()
            if folder.parent not in {p.resolve() for p in stages}:raise CommandError('Unsafe cleanup journal.')
            journal=FileJournal();journal.folder=folder;journal.context=context
            for entry in data['moves']:
                original=Path(entry['original']).resolve();target=Path(entry['staged']).resolve()
                try:relative=storage_relative(original)
                except ValidationError as exc:raise CommandError('Unsafe original file path.') from exc
                if relative=='.' or target.parent!=folder or not target.name.isdecimal():raise CommandError('Unsafe staged file path.')
                journal.moved.append((original,target))
                if entry.get('tree'):journal.trees.add(target)
            journal.finish();done+=1
        self.stdout.write(f'{done} committed book cleanup journal(s) completed.')
