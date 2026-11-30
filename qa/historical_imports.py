"""Audited preview and all-or-nothing historical monthly registration."""
from pathlib import Path
from hashlib import sha256
import uuid
import json
from copy import deepcopy
from django.core.exceptions import ValidationError,PermissionDenied
from django.db import transaction
from .models import Machine,WorkbookTemplateVersion,WorkbookTemplate,HistoricalWorkbookImport,QABook
from .workbook_services import authorize_machine,authorize_template,read_version,private_path,latest_version,validate_workbook
from .workbook_qa_services import require_regular,start_workbook
from .master_workbooks import master_working,stable_bytes
from .historical_matching import plan_import,prepare_import,parse_reference,read_date
from .marked_workbooks import package_data
from .services import audit
from .legacy_labels import normalize_legacy
from .import_labels import add_missing_labels,apply_label_bindings

def cancel_preview(user,machine,batch,*,reason='User canceled the unfinished import preview.'):
    """Discard only unfinished sources; serialize against importing this batch."""
    from django.db import connection
    from .deletion_services import FileJournal
    journal=FileJournal();committed=False
    try:
        with transaction.atomic():
            machine=Machine.objects.select_for_update().select_related('site').get(pk=machine.pk)
            authorize_machine(user,machine)
            items=list(HistoricalWorkbookImport.objects.select_for_update().filter(batch=batch,machine=machine).order_by('pk'))
            if not user.is_active or (not user.is_superuser and any(i.created_by_id!=user.pk for i in items)):raise PermissionDenied('Cancel only your own import previews.')
            pending=[i for i in items if i.record_id is None]
            for item in pending:journal.stage(item.relative_path)
            if pending:
                audit(user,'historical_import.canceled',f'import-batch:{batch}',before={'machine':machine.pk,'sources':[{'id':i.pk,'sha256':i.sha256,'size':i.size} for i in pending]},after={'removed_previews':len(pending),'completed_preserved':sum(i.record_id is not None for i in items)},reason=reason)
                with connection.cursor() as c:
                    c.execute("SELECT current_setting('qa.history_purge',true)");previous=c.fetchone()[0] or 'off'
                    c.execute("SELECT set_config('qa.history_purge','on',true)")
                HistoricalWorkbookImport.objects.filter(pk__in=[i.pk for i in pending],record__isnull=True).delete()
                with connection.cursor() as c:c.execute("SELECT set_config('qa.history_purge',%s,true)",[previous])
                transaction.on_commit(journal.finish,robust=True)
        committed=True
        return {'removed':len(pending),'pending_cleanup':bool(journal.moved) and journal.folder.exists()}
    except Exception:
        if not committed:journal.restore()
        raise

def matching_material(template_data,data):
    normalized,corrections=normalize_legacy(data)
    plan=plan_import(template_data,normalized)
    labeled,labels=add_missing_labels(template_data,normalized,plan)
    if any(item.get('existing_blank') for item in labels['labels']):plan=plan_import(template_data,labeled)
    else:plan['source_sha256']=sha256(labeled).hexdigest()  # Additive label sheet leaves original worksheet matches intact.
    apply_label_bindings(plan,labels)
    plan['label_insertions']=labels
    plan['matching_source_sha256']=plan['source_sha256']
    plan['source_sha256']=sha256(data).hexdigest()
    plan['normalization']=corrections
    plan['review_token']=sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest()
    return labeled,plan

def matching_plan(template_data,data):return matching_material(template_data,data)[1]

def effective_plan(item):
    plan=matching_plan(read_version(item.template_version),source_bytes(item))
    plan['duplicate']=item.plan.get('duplicate',False)
    return plan

def preview(user,machine,source_id,uploads):
    require_regular(user);authorize_machine(user,machine)
    if not 1<=len(uploads)<=12:raise ValidationError('Select between 1 and 12 monthly .xlsx spreadsheets.')
    if sum(u.size for u in uploads)>100*1024*1024:raise ValidationError('Select no more than 100 MB per batch.')
    version=WorkbookTemplateVersion.objects.select_related('template__machine__site').get(pk=source_id)
    authorize_template(user,version.template)
    if version.template.machine_id!=machine.pk or version.template.frequency!='monthly' or not version.template.is_active:raise ValidationError('Choose an active monthly template for this linac.')
    if latest_version(version.template).pk!=version.pk:raise ValidationError('The template changed. Reload before uploading.')
    if version.template.working_path:version=master_working(user,version.template_id,snapshot=True)[2]
    template_data=read_version(version);batch=uuid.uuid4();written=[]
    try:
        with transaction.atomic():
            for upload in uploads:
                data=upload.read();validate_workbook(data,upload.name);plan=matching_plan(template_data,data)
                if sum(i.plan['total'] for i in HistoricalWorkbookImport.objects.filter(batch=batch))+plan['total']>18000:raise ValidationError('Too many fields for one review. Import fewer workbooks at a time.')
                plan['duplicate']=HistoricalWorkbookImport.objects.filter(machine=machine,sha256=plan['source_sha256'],record__isnull=False).exists()
                relative=f'_History/Imports/{uuid.uuid4().hex}/source.xlsx';path=private_path(relative);path.parent.mkdir(parents=True);path.write_bytes(data);written.append(path)
                item=HistoricalWorkbookImport.objects.create(batch=batch,machine=machine,template_version=version,created_by=user,relative_path=relative,sha256=sha256(data).hexdigest(),size=len(data),original_filename=Path(upload.name.replace('\\','/')).name[:200],plan=plan)
                audit(user,'historical_import.previewed',f'historical-import:{item.pk}',after={'machine':machine.pk,'source_sha256':item.sha256,'template_version':version.pk,'matched':plan['matched'],'total':plan['total']})
        return batch
    except Exception:
        for path in written:path.unlink(missing_ok=True);path.parent.rmdir()
        raise

def source_bytes(item):
    try:data=private_path(item.relative_path).read_bytes()
    except OSError as exc:raise ValidationError('The retained original is unavailable.') from exc
    if len(data)!=item.size or sha256(data).hexdigest()!=item.sha256:raise ValidationError('The retained original is missing or changed.')
    return data

def batch_items(user,machine,batch,*,derive=True):
    require_regular(user);authorize_machine(user,machine)
    items=list(HistoricalWorkbookImport.objects.filter(batch=batch,machine=machine).select_related('template_version__template').order_by('pk'))
    if not items:raise ValidationError('Import preview not found.')
    if any(i.created_by_id!=user.pk for i in items):raise PermissionDenied('This import preview belongs to another user.')
    if derive:
        for item in items:item.plan=effective_plan(item)
    return items

def commit(user,machine,batch,reviews,confirmed):
    if not confirmed:raise ValidationError('Confirm the linac, field bindings and historical methods/date review.')
    require_regular(user);authorize_machine(user,machine);written=[];new_books=[];created=[]
    try:
        with transaction.atomic():
            machine=Machine.objects.select_for_update().select_related('site').get(pk=machine.pk)
            items=batch_items(user,machine,batch,derive=False)
            items=list(HistoricalWorkbookImport.objects.select_for_update().filter(pk__in=[i.pk for i in items]).select_related('template_version__template').order_by('pk'))
            if any(i.record_id for i in items):raise ValidationError('This batch was already imported. Upload again for a separate run.')
            selected=[i for i in items if reviews.get(i.pk,{}).get('include')]
            if not selected:raise ValidationError('Select at least one workbook to import.')
            initial_books=set(QABook.objects.filter(machine=machine).values_list('pk',flat=True))
            for item in selected:
                template=WorkbookTemplate.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=item.template_version.template_id)
                authorize_template(user,template)
                if not template.is_active or template.frequency!='monthly' or template.machine_id!=machine.pk or latest_version(template).pk!=item.template_version_id:raise ValidationError('The active monthly template changed. Start a new preview.')
                if template.working_path and sha256(stable_bytes(private_path(template.working_path))).hexdigest()!=item.plan['template_sha256']:raise ValidationError('The saved linac template changed. Start a new preview.')
                review=reviews[item.pk];item.plan=effective_plan(item)
                if review.get('plan_token')!=item.plan['review_token']:raise ValidationError('The import review changed. Reload and review the current normalization/bindings before importing.')
                raw=source_bytes(item);data,material_plan=matching_material(read_version(item.template_version),raw)
                corrections=material_plan['normalization']
                prepared_plan=deepcopy(item.plan);prepared_plan['source_sha256']=item.plan['matching_source_sha256']
                named,manifest=prepare_import(data,prepared_plan,review['bindings'])
                manifest['normalization']=corrections
                manifest['label_insertions']=material_plan['label_insertions']
                actual=None;date_name=item.plan.get('date_name');binding=review['bindings'].get(date_name,'') if date_name else ''
                if binding:
                    sheets,_,_,_=package_data(data);actual=read_date(data,*parse_reference(binding,{s['name']:s for s in sheets}))
                if (not actual or actual!=review['date'].isoformat()) and not review['reason'].strip():raise ValidationError('Explain the date override or missing output date for '+item.original_filename)
                from .book_services import create_book
                book=create_book(user,machine.pk,str(review['date'].year),existing=True)
                if book.pk not in initial_books and book.relative_folder not in new_books:new_books.append(book.relative_folder)
                record=start_workbook(user,machine_id=machine.pk,source_id=item.template_version_id,run_date=review['date'],label=('Imported '+item.original_filename)[:160],book_id=book.pk,import_data=named)
                written.append(private_path(record.working_path));manifest.update(output_date_detected=actual,run_date=review['date'].isoformat(),date_reason=review['reason'],source_sha256=item.sha256,template_sha256=item.plan['template_sha256'],template_version=item.template_version_id)
                item.record=record;item.review=manifest;item.save(update_fields=['record','review'])
                audit(user,'historical_import.completed',f'historical-import:{item.pk}',after={'qa':record.pk,'machine':machine.pk,'source_sha256':item.sha256,'output_sha256':manifest['output_sha256'],'run_date':manifest['run_date'],'names_added':manifest['names_added'],'book':book.pk})
                created.append(record)
        return created
    except Exception:
        for path in reversed(written):
            path.unlink(missing_ok=True)
            try:path.parent.rmdir()
            except OSError:pass
        for relative in reversed(new_books):
            try:private_path(relative).rmdir()
            except OSError:pass
        raise
