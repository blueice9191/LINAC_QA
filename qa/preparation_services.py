from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import uuid
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import transaction
from .models import PreparationSource,PreparedWorkbook
from .marked_workbooks import scan_marked,build_prepared,exclude_new_fields
from .workbook_services import validate_workbook,read_version,private_path
from .services import audit


def authorize_preparation(user,source):
    if source.created_by_id!=user.pk and not user.is_superuser:raise PermissionDenied('This preparation belongs to another user.')


def write_private(path,data):
    target=private_path(path);target.parent.mkdir(parents=True,exist_ok=True)
    temporary=target.with_suffix('.writing')
    try:temporary.write_bytes(data);temporary.replace(target)
    finally:temporary.unlink(missing_ok=True)
    return target


def upload_marked(user,data,filename):
    validate_workbook(data,filename)
    try:plan=scan_marked(data)
    except (KeyError,IndexError,ValueError,TypeError) as exc:raise ValidationError('The workbook marking/layout cannot be read safely. Check explicit red/purple fills and valid names.') from exc
    written=None
    try:
        with transaction.atomic():
            relative=f'preparations/{uuid.uuid4().hex}/source.xlsx'
            source=PreparationSource.objects.create(relative_path=relative,sha256=sha256(data).hexdigest(),size=len(data),
                original_filename=Path(filename.replace('\\','/')).name[:200],manifest=plan,created_by=user)
            written=write_private(relative,data)
            audit(user,'workbook_preparation.uploaded',f'preparation:{source.pk}',after={'source_sha256':source.sha256,'counts':plan['counts']})
            return source
    except Exception:
        if written:written.unlink(missing_ok=True)
        raise


def apply_review(plan,values):
    plan=deepcopy(plan)
    for index,section in enumerate(plan['sections']):section['label']=values[f'section_{index}'].strip()
    for index,item in enumerate(plan['fields']):
        if item['existing'] and not item.get('needs_review'):continue
        item['field']['label']=values[f'field_{index}'].strip()
        if item['section'] is not None:
            item['field']['role']=values[f'role_{index}']
            item['field']['unit']=values[f'unit_{index}'].strip() or None
            item['field']['unit_status']='user reviewed' if item['field']['unit'] else 'not applicable' if item['field']['role']!='numeric measurement' else 'unconfirmed; review'
    excluded={(f['sheet'],f['cell']) for i,f in enumerate(plan['fields']) if not f['existing'] and not values.get(f'include_{i}')}
    plan=exclude_new_fields(plan,excluded);plan['review_confirmed']=bool(values.get('confirmed'))
    if not plan['review_confirmed']:raise ValidationError('Confirm review of the proposed labels and metadata.')
    return plan


def generate_prepared(user,source_id,values):
    written=None
    try:
        with transaction.atomic():
            source=PreparationSource.objects.select_for_update().get(pk=source_id);authorize_preparation(user,source)
            plan=apply_review(source.manifest,values);data,verified=build_prepared(read_version(source),plan)
            latest=source.outputs.order_by('-number').first();number=latest.number+1 if latest else 1
            relative=str(Path(source.relative_path).parent.as_posix())+f'/prepared-{number}-{uuid.uuid4().hex}.xlsx'
            output=PreparedWorkbook.objects.create(source=source,number=number,relative_path=relative,sha256=verified['output_sha256'],size=len(data),
                original_filename=Path(source.original_filename).stem[:150]+'_Prepared.xlsx',manifest={'plan':plan,'verification':verified},created_by=user)
            written=write_private(relative,data)
            audit(user,'workbook_preparation.generated',f'prepared-workbook:{output.pk}',after={
                'source':source.pk,'sha256':output.sha256,'counts':verified['counts'],'number':number})
            return output
    except Exception:
        if written:written.unlink(missing_ok=True)
        raise
