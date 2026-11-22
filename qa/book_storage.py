"""Hash-verified folder reorganization with retained rollback copies."""
from pathlib import Path,PurePosixPath
import json,uuid,os,ctypes
from django.conf import settings
from django.db import transaction
from django.core.exceptions import ValidationError
from .storage_relocation import copy_tree_verified
from .workbook_services import private_path


def assert_closed(path):
    if os.name!='nt':return
    from ctypes import wintypes
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
    kernel.CreateFileW.restype=wintypes.HANDLE
    handle=kernel.CreateFileW(str(path),0x80000000,0,None,3,0,None)
    if handle==ctypes.c_void_p(-1).value:raise ValidationError('Close QA spreadsheets in Excel before moving them into book folders. No changes were applied.')
    kernel.CloseHandle.argtypes=[wintypes.HANDLE];kernel.CloseHandle(handle)


def reorganize_books(apps=None,rollback_root=None):
    if apps:
        Book=apps.get_model('qa','QABook');Record=apps.get_model('qa','WorkbookQARecord');Workspace=apps.get_model('qa','TemplateWorkspace');Audit=apps.get_model('qa','AuditEvent')
    else:
        from .models import QABook as Book,WorkbookQARecord as Record,TemplateWorkspace as Workspace,AuditEvent as Audit
    plans=[];moved=[];manifest_path=None;created_dirs=[]
    root=Path(rollback_root or settings.BASE_DIR/'.runtime'/'book-layout-rollback')/uuid.uuid4().hex
    try:
        with transaction.atomic():
            rows=list(Record.objects.select_for_update().order_by('pk'))
            for record in rows:
                label=str(record.period.year)
                workspace=Workspace.objects.filter(machine_id=record.machine_id).first()
                base=workspace.relative_folder if workspace else f'_History/BookFolders/Linac_{record.machine_id}'
                book=Book.objects.filter(pk=record.book_id).first() if record.book_id else None
                if book and book.machine_id!=record.machine_id:raise ValidationError('A QA book belongs to another linac; review before relocating.')
                if not book:
                    book,_=Book.objects.get_or_create(machine_id=record.machine_id,label=label,defaults={'relative_folder':base+'/'+label,'created_by_id':record.editor_id})
                if not record.working_path:
                    record.book_id=book.pk;record.save(update_fields=['book']);continue
                old=PurePosixPath(record.working_path);parent=private_path(old.parent.as_posix());target_relative=book.relative_folder+'/'+old.parent.name+'/'+old.name
                if record.working_path==target_relative:
                    record.book_id=book.pk;record.save(update_fields=['book']);continue
                source=private_path(record.working_path);target=private_path(target_relative).parent
                if not source.is_file():raise ValidationError('A QA working file is missing. Restore it before reorganizing folders.')
                if target.exists():raise ValidationError('A destination QA folder already exists; nothing will be overwritten.')
                if any(p['old_folder']==old.parent.as_posix() for p in plans):raise ValidationError('Two QA records share a folder; review before relocating.')
                for file in parent.rglob('*'):
                    if file.is_file():assert_closed(file)
                plans.append({'record':record,'book':book,'old':record.working_path,'new':target_relative,'old_folder':old.parent.as_posix(),'new_folder':str(PurePosixPath(target_relative).parent),'source':parent,'target':target})
            if plans:
                root.mkdir(parents=True);manifest_path=root/'manifest.json'
                manifest={'status':'prepared','storage_root':str(Path(settings.WORKBOOK_TEMPLATE_ROOT).resolve()),'moves':[]}
                for plan in plans:
                    files=copy_tree_verified(plan['source'],root/'files'/str(plan['record'].pk));plan['files']=files
                    manifest['moves'].append({'record':plan['record'].pk,'old':plan['old'],'new':plan['new'],'files':files})
                manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
                from hashlib import sha256
                for plan in plans:
                    if not plan['target'].parent.exists():plan['target'].parent.mkdir(parents=True);created_dirs.append(plan['target'].parent)
                    plan['source'].rename(plan['target']);moved.append(plan)
                    for item in plan['files']:
                        if sha256((plan['target']/item['path']).read_bytes()).hexdigest()!=item['sha256']:raise ValidationError('Folder verification failed; restoring original locations.')
                    record=plan['record'];record.working_path=plan['new'];record.book_id=plan['book'].pk;record.save(update_fields=['working_path','book'])
                    Audit.objects.create(actor_id=record.editor_id,action='workbook_qa.book_relocated',target=f'workbook-qa:{record.pk}',before={'working_path':plan['old']},after={'working_path':plan['new'],'book':plan['book'].pk},reason='Verified book-folder upgrade; exact prior bytes retained in rollback copy.')
                manifest['status']='verified';manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        return len(plans)
    except Exception:
        for plan in reversed(moved):
            if plan['target'].exists():plan['target'].rename(plan['source'])
        for directory in reversed(created_dirs):
            try:directory.rmdir()
            except OSError:pass
        if manifest_path:
            manifest['status']='rolled_back';manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        raise
