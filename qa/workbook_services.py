"""Private, versioned workbook-template storage and audited role-scoped operations."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import uuid
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction, IntegrityError
from .models import Site, Machine, TemplateWorkspace, WorkbookTemplate, WorkbookTemplateVersion
from .services import require_machine, require_site, audit

MAX_FILE_BYTES=25*1024*1024


def storage_root():
    return Path(getattr(settings,'WORKBOOK_TEMPLATE_ROOT',settings.BASE_DIR/'AllSites')).resolve()


def private_path(relative):
    from .models import ArchivedStorageFile
    from .storage_paths import resolve,archive_root_for
    try:
        from pathlib import PurePosixPath
        from django.db.models import Q
        ancestors=[str(p) for p in PurePosixPath(relative).parents if str(p)!='.']
        archived=ArchivedStorageFile.objects.filter(Q(relative_path=relative)|Q(relative_path__in=ancestors,is_directory=True)).exists()
        return resolve(relative,storage_root(),archive_root_for(storage_root(),settings.BASE_DIR,getattr(settings,'WORKBOOK_ARCHIVE_ROOT',None)),archived)
    except (ValueError,TypeError) as exc:raise ValidationError('Invalid managed file location.') from exc

def storage_relative(path):
    from .storage_paths import archive_root_for
    path=Path(path).resolve();archive=archive_root_for(storage_root(),settings.BASE_DIR,getattr(settings,'WORKBOOK_ARCHIVE_ROOT',None))
    for root in [archive,storage_root()]:
        if path.is_relative_to(root):return path.relative_to(root).as_posix()
    raise ValidationError('File is outside managed storage.')


def folder_component(value):
    value=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',value).strip(' .')[:64].rstrip(' .') or 'Unnamed'
    if re.fullmatch(r'CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]',value.split('.')[0],re.I):value='_'+value
    return value


@transaction.atomic
def ensure_site_folder(site):
    site=Site.objects.select_for_update().get(pk=site.pk)
    if not site.storage_folder:
        stem=folder_component(site.name)
        if stem.casefold() in {'goldentemplates','logo','_history'} or Site.objects.filter(storage_folder__iexact=stem).exclude(pk=site.pk).exists() or private_path(stem).exists():
            stem+=f'__s{site.pk}'
        site.storage_folder=stem;site.save(update_fields=['storage_folder'])
    private_path(site.storage_folder).mkdir(parents=True,exist_ok=True)
    return site.storage_folder


@transaction.atomic
def ensure_workspace(machine):
    # All callers acquire the linac before its site, including creation and migration.
    machine=Machine.objects.select_for_update().select_related('site').get(pk=machine.pk)
    parent=ensure_site_folder(machine.site)
    existing=TemplateWorkspace.objects.filter(machine=machine).first()
    if existing:
        relative=existing.relative_folder
    else:
        relative=parent+'/'+folder_component(machine.name)
        if TemplateWorkspace.objects.filter(relative_folder__iexact=relative).exists() or private_path(relative).exists():
            relative+=f'__l{machine.pk}'
        existing=TemplateWorkspace.objects.create(machine=machine,relative_folder=relative)
    private_path(relative+'/LinacTemplates').mkdir(parents=True,exist_ok=True)
    return existing


def permitted_machines(user):
    query=Machine.objects.filter(is_deleted=False,site__is_deleted=False)
    if not user.is_superuser:query=query.filter(users=user,site__members=user)
    return query.select_related('site').distinct().order_by('site__name','name','pk')


def authorize_machine(user,machine):
    require_machine(user,machine);require_site(user,machine.site)
    if machine.is_deleted:raise PermissionDenied('This linac is no longer active.')


def authorize_template(user,template,write=False):
    if template.is_deleted:raise PermissionDenied('This template has been retired.')
    if template.machine_id:authorize_machine(user,template.machine)
    elif write and not user.is_superuser:raise PermissionDenied('Only administrators may change golden templates.')


def validate_workbook(data,filename):
    if not filename.lower().endswith('.xlsx'):raise ValidationError('Choose an .xlsx workbook.')
    if not data or len(data)>MAX_FILE_BYTES:raise ValidationError('Workbook must be between 1 byte and 25 MB.')
    try:
        with ZipFile(BytesIO(data)) as archive:
            parts=archive.infolist();names=[p.filename for p in parts]
            if len(parts)>20000 or sum(p.file_size for p in parts)>150*1024*1024:
                raise ValidationError('Workbook package is too large.')
            if len(set(names))!=len(names) or any(n.startswith('/') or '\\' in n or '..' in n.split('/') for n in names):
                raise ValidationError('Invalid workbook package paths.')
            if not {'[Content_Types].xml','_rels/.rels','xl/workbook.xml','xl/_rels/workbook.xml.rels'}.issubset(names):
                raise ValidationError('The file is not an Excel workbook package.')
            if any('vbaproject' in n.lower() for n in names):raise ValidationError('Macro-enabled workbooks are not supported here.')
            xml=archive.read('xl/workbook.xml')
            if len(xml)>4*1024*1024 or b'<!DOCTYPE' in xml or b'<!ENTITY' in xml:
                raise ValidationError('Unsupported workbook XML.')
            workbook=ET.fromstring(xml)
            ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            if workbook.tag!='{'+ns['s']+'}workbook' or not workbook.findall('s:sheets/s:sheet',ns):
                raise ValidationError('The workbook has no readable worksheet definitions.')
            relationships={r.get('Id'):r for r in ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
            import posixpath
            for sheet in workbook.findall('s:sheets/s:sheet',ns):
                relation=relationships.get(sheet.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'))
                if relation is None or relation.get('TargetMode')=='External':raise ValidationError('Invalid worksheet relationship.')
                target=relation.get('Target','')
                member=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
                if member not in names:raise ValidationError('A worksheet file is missing from this workbook.')
    except (BadZipFile,ET.ParseError,KeyError,RuntimeError) as exc:
        raise ValidationError('The workbook cannot be read as a valid .xlsx file.') from exc


def read_version(version):
    try:data=private_path(version.relative_path).read_bytes()
    except OSError as exc:raise ValidationError('The retained workbook file is unavailable.') from exc
    if len(data)!=version.size or sha256(data).hexdigest()!=version.sha256:
        raise ValidationError('The retained workbook file changed outside the platform. Restore its saved version or publish a replacement.')
    return data


def latest_version(template):
    version=template.versions.order_by('-number').first()
    if not version:raise ValidationError('This template has no saved workbook.')
    return version


def template_state(template):
    version=template.versions.order_by('-number').first()
    return {'id':template.pk,'machine':template.machine_id,'name':template.name,'frequency':template.frequency,
            'revision':template.revision,'active':template.is_active,'deleted':template.is_deleted,'source_version':template.source_version_id,
            'version':version.pk if version else None,'sha256':version.sha256 if version else None}


def mutate_template(user,action,*,template_id=None,machine_id=None,revision=None,name='',frequency=None,
                    data=None,filename='',reason='',confirmed=False,expected_master_sha=None):
    written=[]
    try:
        with transaction.atomic():
            from django.db import connection
            with connection.cursor() as c:c.execute('SELECT pg_advisory_xact_lock(84732612)')
            original=None
            if template_id:
                owner_machine=WorkbookTemplate.objects.values_list('machine_id',flat=True).get(pk=template_id)
                if owner_machine:Machine.objects.select_for_update().get(pk=owner_machine)
                original=WorkbookTemplate.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=template_id)
                authorize_template(user,original,write=action!='inherit')
                if original.revision!=revision:raise ValidationError('This template changed in another tab. Reload before saving.')
            if action not in {'add','edit','duplicate','inherit','delete'}:raise ValidationError('Unknown template operation.')
            reason=reason.strip()
            if not reason:raise ValidationError('Enter a reason for this change.')
            if action=='add':
                if not user.is_superuser:raise PermissionDenied('Only administrators add golden templates.')
                if frequency not in ('monthly','annual'):raise ValidationError('Choose monthly or annual.')
                if data is None:raise ValidationError('Choose the workbook to upload.')
                target_machine=None
            elif action=='inherit':
                if not original or original.machine_id:raise ValidationError('Choose a golden template to inherit.')
                target_machine=Machine.objects.select_for_update().select_related('site').get(pk=machine_id)
                authorize_machine(user,target_machine)
            elif action in {'edit','duplicate','delete'}:
                if not original:raise ValidationError('Choose a template first.')
                target_machine=original.machine
            if action=='delete':
                if not confirmed:raise ValidationError('Confirm template deletion.')
                before=template_state(original);original.is_deleted=True;original.revision+=1;original.save()
                audit(user,'workbook_template.deleted',f'workbook-template:{original.pk}',before,template_state(original),reason)
                if not original.machine_id:
                    from .storage_cleanup import archive_files
                    archive_files(user,list(original.versions.values_list('relative_path',flat=True)),written)
                return original
            if not name.strip() or len(name.strip())>160:raise ValidationError('Enter a template name of up to 160 characters.')
            source=None
            if original and action in {'duplicate','inherit'}:
                if original.machine_id and original.working_path:
                    from .master_workbooks import master_working
                    source=master_working(user,original.pk,snapshot=True,rollback_paths=written)[2]
                else:source=latest_version(original)
                data=read_version(source);filename=source.original_filename
                frequency=original.frequency
            before=template_state(original) if action=='edit' else {}
            if action=='edit' and data is not None and original.working_path:
                from .master_workbooks import master_working
                captured=master_working(user,original.pk,snapshot=True,rollback_paths=written)[2]
                if expected_master_sha and captured.sha256!=expected_master_sha:raise ValidationError('The saved master changed after review. Reload and review again.')
                original.refresh_from_db()
            if action=='edit':
                template=original;template.name=name.strip();template.revision+=1;template.save()
            else:
                template=WorkbookTemplate.objects.create(machine=target_machine,name=name.strip(),frequency=frequency,
                    source_version=source,created_by=user)
            if data is not None:
                validate_workbook(data,filename)
                workspace=ensure_workspace(target_machine).relative_folder+'/LinacTemplates' if target_machine else 'GoldenTemplates'
                number=(template.versions.order_by('-number').values_list('number',flat=True).first() or 0)+1
                relative=f'{workspace}/{folder_component(template.name)}_T{template.pk}_v{number:04d}.xlsx'
                destination=private_path(relative);destination.parent.mkdir(parents=True,exist_ok=True)
                temporary=destination.with_suffix('.writing')
                try:
                    temporary.write_bytes(data);temporary.replace(destination);written.append(destination)
                finally:
                    temporary.unlink(missing_ok=True)
                WorkbookTemplateVersion.objects.create(template=template,number=number,relative_path=relative,
                    sha256=sha256(data).hexdigest(),size=len(data),original_filename=Path(filename.replace('\\','/')).name[:200],created_by=user)
            if data is not None and action=='edit' and template.working_path:
                # Use a new working file; an already-open old master can no longer overwrite the replacement.
                relative=ensure_workspace(target_machine).relative_folder+f'/LinacTemplates/Master_T{template.pk}_v{number}.xlsx'
                destination=private_path(relative);destination.write_bytes(data);written.append(destination)
                template.working_path=relative;template.save(update_fields=['working_path'])
            audit(user,'workbook_template.'+action,f'workbook-template:{template.pk}',before,template_state(template),reason)
            if not template.machine_id:
                from .storage_cleanup import archive_files
                archive_files(user,list(template.versions.exclude(pk=latest_version(template).pk).values_list('relative_path',flat=True)),written)
            return template
    except Exception:
        for path in written:path.unlink(missing_ok=True)
        raise


@transaction.atomic
def set_template_active(user,pk,*,revision,active):
    initial=WorkbookTemplate.objects.get(pk=pk)
    if not initial.machine_id:raise ValidationError('Activation applies only to linac templates.')
    Machine.objects.select_for_update().get(pk=initial.machine_id)
    template=WorkbookTemplate.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=pk)
    authorize_template(user,template,write=True)
    if template.revision!=revision:raise ValidationError('This template changed in another tab. Reload before changing activation.')
    before=template_state(template);template.is_active=bool(active);template.revision+=1;template.save(update_fields=['is_active','revision'])
    audit(user,'workbook_template.activated' if active else 'workbook_template.deactivated',f'workbook-template:{pk}',before,template_state(template),'Template availability for future QA only.')
    return template
