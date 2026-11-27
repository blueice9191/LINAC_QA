"""Reference-aware archive publication; no historical row is rewritten."""
from hashlib import sha256
from pathlib import Path
from datetime import timedelta
import json,shutil,logging,re
from django.conf import settings
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import transaction,connection
from django.utils import timezone
from django.apps import apps
from .models import ArchivedStorageFile,WorkbookTemplate,WorkbookTemplateVersion,Site,WorkbookQARecord,DicomAnalysis,LegacyWorkbookArchive
from .storage_paths import checked,archive_root_for
from .workbook_services import storage_root
from .book_storage import assert_closed
from .services import audit

VERIFICATION_SITES={'DICOM Verification 931f81b9','Import verification 04bcb4','Monthly workbook browser trial','Template verification site'}

def archive_root():return archive_root_for(storage_root(),settings.BASE_DIR,getattr(settings,'WORKBOOK_ARCHIVE_ROOT',None))

def require_admin(user):
    if not user.is_active or not user.is_superuser:raise PermissionDenied('Administrator only.')

def references():
    result={}
    for model in apps.get_app_config('qa').get_models():
        if model is ArchivedStorageFile:continue
        fields=[f.name for f in model._meta.fields if f.name in {'relative_path','working_path'}]
        has_hash=any(f.name=='sha256' for f in model._meta.fields)
        for row in model.objects.values(*fields,*(['sha256'] if has_hash else [])) if fields else []:
            for field in fields:
                if row[field]:
                    values=result.setdefault(row[field],set())
                    if field=='relative_path' and row.get('sha256'):values.add(row['sha256'])
    for r in LegacyWorkbookArchive.objects.filter(kind='revision'):
        if r.data.get('relative_path'):
            values=result.setdefault(r.data['relative_path'],set())
            if r.data.get('sha256'):values.add(r.data['sha256'])
    return result

def file_info(path):
    assert_closed(path);before=path.stat();data=path.read_bytes();after=path.stat()
    if (before.st_mtime_ns,before.st_size)!=(after.st_mtime_ns,after.st_size):raise ValidationError('A file is changing. Retry after saving and closing it.')
    return {'size':len(data),'sha256':sha256(data).hexdigest(),'mtime_ns':after.st_mtime_ns}

def preview(user):
    require_admin(user)
    if DicomAnalysis.objects.filter(state='running').exists():raise ValidationError('Wait for running DICOM analysis before cleanup.')
    root=storage_root();refs=references();golden={}
    for t in WorkbookTemplate.objects.filter(machine__isnull=True):
        latest=t.versions.order_by('-number').first()
        for v in t.versions.all():golden[v.relative_path]=(t.is_deleted or v.pk!=getattr(latest,'pk',None))
    retired=[]
    for s in Site.objects.filter(is_deleted=True,name__in=VERIFICATION_SITES):
        if s.storage_folder and not s.machine_set.filter(is_deleted=False).exists():retired.append(s.storage_folder+'/')
    archive=[];temporary=[];protected=[]
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or p.is_junction():raise ValidationError('Cleanup cannot follow linked storage paths.')
        if not p.is_file() or p.is_relative_to(archive_root()):continue
        rel=p.relative_to(root).as_posix();checked(root,rel)
        history=rel.startswith(('_History/','preparations/')) and not rel.startswith(('_History/Deletion/','_History/.deleting/'))
        retire=any(rel.startswith(prefix) for prefix in retired)
        # Archive known retained evidence only; never guess from a filename.
        if retire or ((history or golden.get(rel,False)) and rel in refs):
            info=file_info(p)
            if refs.get(rel) and refs[rel]!={info['sha256']}:raise ValidationError('Retained evidence failed its recorded hash check: '+rel)
            archive.append({'path':rel,'reason':'Retained history' if history else 'Retired verification site' if retire else 'Deleted/superseded golden template',**info})
        elif re.search(r'_T[0-9]+_v[0-9]{4,}\.writing$',p.name) and rel not in refs and timezone.now().timestamp()-p.stat().st_mtime>timedelta(days=1).total_seconds() and (rel.startswith('GoldenTemplates/') or '/LinacTemplates/' in rel):
            temporary.append({'path':rel,'reason':'Unreferenced interrupted-write file older than 24 hours',**file_info(p)})
        else:protected.append(rel)
    value={'archive':archive,'temporary':temporary,'protected':protected,'retired_prefixes':sorted(retired)}
    value['token']=sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
    return value

def archive_files(user,relative_paths,rollback_paths):
    """Copy/verify first, publish immutable aliases atomically, remove old copies last."""
    for relative in relative_paths:
        source=checked(storage_root(),relative)
        if not source.is_file():continue
        info=file_info(source);target=checked(archive_root(),relative);target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            if file_info(target)['sha256']!=info['sha256']:raise ValidationError('Archive destination has different contents: '+relative)
        else:
            shutil.copy2(source,target);rollback_paths.append(target)
            if file_info(target)['sha256']!=info['sha256']:raise ValidationError('Archive copy verification failed.')
        entry,created=ArchivedStorageFile.objects.get_or_create(relative_path=relative,defaults={'sha256':info['sha256'],'size':info['size'],'created_by':user})
        if entry.sha256!=info['sha256'] or entry.size!=info['size']:raise ValidationError('Archived evidence differs from its recorded hash.')
        if created:audit(user,'storage.archived',f'archive:{entry.pk}',before={'path':relative,'root':'AllSites'},after={'path':relative,'root':'Archive','sha256':info['sha256'],'size':info['size']})
        def finish(source=source,info=info):
            try:
                if source.exists():
                    if file_info(source)['sha256']!=info['sha256']:raise ValidationError('Original changed before archive cleanup.')
                    source.unlink()
            except (OSError,ValidationError):logging.getLogger(__name__).warning('Archive published; original-copy removal pending: %s',source)
        transaction.on_commit(finish,robust=True)

def prune_empty(prefixes):
    root=storage_root()
    paths=[]
    for prefix in prefixes:
        base=checked(root,prefix.rstrip('/'));paths.extend([base,*base.rglob('*')] if base.exists() else [])
    for p in sorted(paths,key=lambda p:len(p.parts),reverse=True):
        if p.is_dir() and not p.is_symlink() and not p.is_junction() and not p.is_relative_to(archive_root()):
            try:p.rmdir()
            except OSError:pass

def cleanup(user,*,token,confirmed):
    require_admin(user);copies=[];committed=False
    from .deletion_services import FileJournal
    journal=FileJournal()
    try:
        with transaction.atomic():
            with connection.cursor() as c:c.execute('SELECT pg_advisory_xact_lock(84732612)')
            plan=preview(user)
            if not confirmed or plan['token']!=token:raise ValidationError('Review and confirm the current cleanup preview again.')
            archive_files(user,[f['path'] for f in plan['archive']],copies)
            # Retired workspaces retain folder resolution for books, QA and DICOM artifacts.
            for prefix in plan['retired_prefixes']:
                relative=prefix.rstrip('/');source=checked(storage_root(),relative)
                if source.exists():
                    target=checked(archive_root(),relative);target.mkdir(parents=True,exist_ok=True)
                    value=[f for f in plan['archive'] if f['path'].startswith(prefix)]
                    entry,created=ArchivedStorageFile.objects.get_or_create(relative_path=relative,defaults={'is_directory':True,'sha256':sha256(json.dumps(value,sort_keys=True).encode()).hexdigest(),'size':sum(f['size'] for f in value),'created_by':user})
                    if created:audit(user,'storage.workspace_archived',f'archive:{entry.pk}',after={'path':relative,'root':'Archive','manifest_sha256':entry.sha256,'size':entry.size})
            for f in plan['temporary']:journal.stage(f['path'])
            audit(user,'storage.cleaned', 'storage',after={'archived':len(plan['archive']),'temporary':len(plan['temporary'])},reason='Administrator confirmed reference-aware cleanup preview.')
            transaction.on_commit(journal.finish,robust=True);transaction.on_commit(lambda:prune_empty(plan['retired_prefixes']+['_History','preparations']),robust=True)
        committed=True
        plan['pending']=[f['path'] for f in plan['archive'] if checked(storage_root(),f['path']).exists()]
        plan['temporary_pending']=bool(plan['temporary']) and journal.folder.exists()
        return plan
    except Exception:
        if not committed:
            journal.restore()
            for path in copies:path.unlink(missing_ok=True)
        raise
