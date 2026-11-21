"""Mutable linac master files, with immutable snapshots at use boundaries."""
from hashlib import sha256
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Machine,WorkbookTemplate,WorkbookTemplateVersion
from .services import audit
from .workbook_services import authorize_template,ensure_workspace,private_path,read_version,validate_workbook,latest_version


def stable_bytes(path):
    try:
        before=path.stat()
        if before.st_size>25*1024*1024:raise ValidationError('Workbook exceeds 25 MB.')
        data=path.read_bytes();after=path.stat()
    except OSError as exc:raise ValidationError('Save and close the workbook in Excel, then try again.') from exc
    if (before.st_mtime_ns,before.st_size)!=(after.st_mtime_ns,after.st_size):raise ValidationError('Excel is saving this file; try again when saving finishes.')
    validate_workbook(data,path.name)
    return data


@transaction.atomic
def master_working(user,template_id,snapshot=False,rollback_paths=None):
    initial=WorkbookTemplate.objects.get(pk=template_id)
    if not initial.machine_id:raise ValidationError('Choose a linac template.')
    Machine.objects.select_for_update().get(pk=initial.machine_id)
    template=WorkbookTemplate.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=template_id)
    authorize_template(user,template,write=True)
    latest=latest_version(template);written=[]
    try:
        if not template.working_path:
            template.working_path=ensure_workspace(template.machine).relative_folder+f'/LinacTemplates/Master_T{template.pk}.xlsx'
            path=private_path(template.working_path)
            if path.exists():raise ValidationError('A master working file already exists outside its record. Contact the administrator.')
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(read_version(latest));written.append(path)
            if rollback_paths is not None:rollback_paths.append(path)
            template.save(update_fields=['working_path'])
            audit(user,'workbook_template.working_created',f'workbook-template:{template.pk}',after={'working_path':template.working_path,'source_version':latest.pk})
        path=private_path(template.working_path)
        if snapshot:
            data=stable_bytes(path);digest=sha256(data).hexdigest()
            if digest!=latest.sha256:
                number=latest.number+1;relative=ensure_workspace(template.machine).relative_folder+f'/LinacTemplates/Snapshot_T{template.pk}_v{number:04d}.xlsx'
                destination=private_path(relative)
                with destination.open('xb') as f:f.write(data)
                written.append(destination)
                if rollback_paths is not None:rollback_paths.append(destination)
                latest=WorkbookTemplateVersion.objects.create(template=template,number=number,relative_path=relative,sha256=digest,size=len(data),original_filename=path.name,created_by=user)
                template.revision+=1;template.save(update_fields=['revision'])
                audit(user,'workbook_template.saved_snapshot',f'workbook-template:{template.pk}',after={'version':latest.pk,'sha256':digest,'working_path':template.working_path},reason='Capture saved Excel master before use; prior versions retained.')
        return template,path,latest
    except Exception:
        for path in written:path.unlink(missing_ok=True)
        raise
