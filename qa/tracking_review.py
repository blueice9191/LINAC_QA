"""Explicit, versioned tracking selection for a saved linac master."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json,posixpath
from xml.sax.saxutils import escape
from zipfile import ZipFile
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction
from .marked_workbooks import embedded_catalog,validate_catalog,CATALOG_NS
from .workbook_extraction import extract_saved,read_xml,catalog_fields
from .workbook_services import authorize_template,private_path,latest_version,read_version,mutate_template
from .master_workbooks import stable_bytes
from .models import WorkbookTemplate,Machine
SALT='linac-tracking-review-v1'


def complete_catalog(catalog):
    result=deepcopy(catalog);groups={g['group_id']:g for g in result['groups']}
    retired=result.pop('retired_tracking',[])
    if not isinstance(retired,list) or len(retired)>5000:raise ValidationError('Invalid retired tracking registry.')
    for entry in retired:
        if not isinstance(entry,dict) or entry.get('group_id') not in groups or not isinstance(entry.get('field'),dict):raise ValidationError('Invalid retired tracking registry.')
        groups[entry['group_id']]['members'].append(entry['field'])
    validate_catalog(result)
    return result


def review_template(user,template_id):
    template=WorkbookTemplate.objects.select_related('machine__site').get(pk=template_id)
    authorize_template(user,template,write=True)
    if not template.machine_id or template.frequency!='monthly':raise ValidationError('Tracking review currently supports monthly linac templates only.')
    data=stable_bytes(private_path(template.working_path)) if template.working_path else read_version(latest_version(template))
    catalog=embedded_catalog(data)
    if catalog is None:raise ValidationError('This workbook needs a reviewed embedded catalog. Use Prepare marked workbook first.')
    full=complete_catalog(catalog);result=extract_saved(data,full)
    active={f['excel_name'] for f in catalog_fields(catalog)}
    pinned={f['excel_name'] for f in full['shared_worksheet_context']}
    pinned|={ref['excel_name'] for g in full['groups'] for ref in g.get('report_context',{}).values() if isinstance(ref,dict) and ref.get('excel_name')}
    groups=[];energies=set()
    for group in full['groups']:
        rows=[]
        for field in group['members']:
            name=field['excel_name'];point=result['fields'][name];energy=str(field.get('dimensions',{}).get('energy_id',''))
            if energy:energies.add(energy)
            source=point.get('source')
            source=(str(source.get('sheet',''))+'!'+str(source.get('cell',''))) if isinstance(source,dict) else (source or 'Unresolved reference')
            energy_label=energy.split('.',1)[-1].replace('_fff',' FFF').replace('mev',' MeV').replace('mv',' MV')
            rows.append({'energy_label':energy_label,'name':name,'label':field['label'],'role':field['role'],'unit':field.get('unit') or '—','energy':energy,'active':name in active,'pinned':name in pinned,'state':point['state'],'source':source})
        groups.append({'label':group['display_label'],'rows':rows})
    token=signing.dumps({'actor':user.pk,'template':template.pk,'revision':template.revision,'sha256':sha256(data).hexdigest()},salt=SALT)
    return {'template':template,'data':data,'catalog':catalog,'full':full,'groups':groups,'energies':[{'id':e,'label':e.split('.',1)[-1].replace('_fff',' FFF').replace('mev',' MeV').replace('mv',' MV')} for e in sorted(energies)],'pinned':pinned,'token':token,'unknown':result['unknown_names']}


def rewrite_selection(data,catalog):
    validate_catalog(catalog);changes={}
    with ZipFile(BytesIO(data)) as original:
        for relation in read_xml(original,'xl/_rels/workbook.xml.rels'):
            if not relation.get('Type','').endswith('/customXml') or relation.get('TargetMode')=='External':continue
            target=relation.get('Target','');part=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            if read_xml(original,part).tag=='{'+CATALOG_NS+'}catalog':
                changes[part]=('<qa:catalog xmlns:qa="'+CATALOG_NS+'">'+escape(json.dumps(catalog,ensure_ascii=False,separators=(',',':')))+'</qa:catalog>').encode('utf-8')
        if len(changes)!=1:raise ValidationError('A single embedded QA catalog is required.')
        output=BytesIO()
        with ZipFile(output,'w') as saved:
            saved.comment=original.comment
            for info in original.infolist():saved.writestr(info,changes.get(info.filename,original.read(info.filename)))
    result=output.getvalue()
    if embedded_catalog(result)!=catalog:raise ValidationError('Updated catalog failed verification.')
    return result


@transaction.atomic
def confirm_tracking(user,template_id,token,selected,reason,confirmed):
    if not confirmed:raise ValidationError('Confirm the tracking selection.')
    if not reason.strip():raise ValidationError('Enter a reason for this change.')
    try:stamp=signing.loads(token,salt=SALT,max_age=1800)
    except signing.BadSignature as exc:raise ValidationError('Tracking review expired or is invalid. Reload and review again.') from exc
    template=WorkbookTemplate.objects.get(pk=template_id)
    if template.machine_id:Machine.objects.select_for_update().get(pk=template.machine_id)
    WorkbookTemplate.objects.select_for_update().get(pk=template_id)
    review=review_template(user,template_id)
    expected={'actor':user.pk,'template':template_id,'revision':review['template'].revision,'sha256':sha256(review['data']).hexdigest()}
    if stamp!=expected:raise ValidationError('The template or saved file changed after review. Reload and review again.')
    all_names={f['excel_name'] for f in catalog_fields(review['full'])}
    selected=set(selected)
    if not selected.issubset(all_names):raise ValidationError('An unreviewed tracking field was selected.')
    selected|=review['pinned']
    catalog=deepcopy(review['full']);retired=[]
    for group in catalog['groups']:
        retained=[]
        for field in group['members']:
            if field['excel_name'] in selected:retained.append(field)
            else:retired.append({'group_id':group['group_id'],'field':field})
        group['members']=retained
    catalog['retired_tracking']=retired
    catalog['tracking_selection_version']=1
    data=rewrite_selection(review['data'],catalog)
    # Existing mutation service snapshots the previous master and writes a new working path.
    return mutate_template(user,'edit',template_id=template_id,revision=review['template'].revision,name=review['template'].name,
        data=data,filename='Tracking_updated.xlsx',reason=reason,expected_master_sha=stamp['sha256'])
