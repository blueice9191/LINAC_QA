from hashlib import sha256
import json
import re
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import WorkbookQARecord,WorkbookQARevision,ExtractionMappingVersion,WorkbookImport
from .services import audit
from .workbook_services import read_version
from .workbook_qa_services import authorize_run
from .workbook_extraction import current_catalog,extract_saved,catalog_for_workbook


def identity_matches(serial,value):
    serial=re.sub(r'[^a-z0-9]','',serial.casefold())
    raw=str(value).casefold();recorded=re.sub(r'[^a-z0-9]','',raw)
    if not serial:return True
    if serial.isdigit():return re.search(r'(?<!\d)'+re.escape(serial)+r'(?!\d)',raw) is not None
    return recorded in {serial,'sn'+serial,'serial'+serial}


@transaction.atomic
def import_revision(user,*,record_id,version_id):
    record=WorkbookQARecord.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=record_id)
    authorize_run(user,record,write=True)
    version=WorkbookQARevision.objects.filter(pk=version_id,record=record).first()
    if not version or not version.returned:raise ValidationError('Upload a saved QA workbook before reading results.')
    data=read_version(version)
    from .marked_workbooks import embedded_catalog
    catalog=catalog_for_workbook(data) if embedded_catalog(data) is not None else current_catalog()
    payload=extract_saved(data,catalog)
    identity=next((payload['fields'][f['excel_name']] for f in catalog['shared_worksheet_context'] if f.get('metric_id')=='machine_identity'),None)
    if identity and identity['state']=='ok':
        if not identity_matches(record.machine.serial,identity['value']):
            payload['identity_mismatch']=True
            payload['warnings'].append('Workbook machine identity does not match this linac serial. Verify/correct the workbook before completion.')
    digest=sha256(json.dumps(catalog,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    mapping,_=ExtractionMappingVersion.objects.get_or_create(sha256=digest,defaults={'catalog':catalog,'created_by':user})
    result=WorkbookImport.objects.create(revision=version,mapping=mapping,payload=payload,created_by=user)
    audit(user,'workbook_qa.imported',f'workbook-qa:{record.pk}',after={
        'import':result.pk,'revision':version.pk,'mapping':mapping.pk,'counts':payload['counts'],'unknown_names':payload['unknown_names']})
    return result
