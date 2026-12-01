"""Frozen current-master selection applied without changing historical field meaning."""
from copy import deepcopy
from django.core.exceptions import ValidationError
from .models import WorkbookTemplate
from .master_workbooks import master_working
from .workbook_services import read_version
from .workbook_extraction import catalog_for_workbook
from .marked_workbooks import embedded_catalog


def capture_policy(user,machine,template_id,written):
    choices=WorkbookTemplate.objects.filter(machine=machine,frequency='monthly',is_active=True,is_deleted=False)
    if template_id:
        template=choices.filter(pk=template_id).first()
        if not template:raise ValidationError('Choose an active monthly template belonging to this linac.')
    else:
        available=list(choices[:2])
        if len(available)!=1:raise ValidationError('Choose one active monthly tracking template, or uncheck current-template tracking to use historical workbook tracking.')
        template=available[0]
    template,_,version=master_working(user,template.pk,snapshot=True,rollback_paths=written)
    data=read_version(version)
    if embedded_catalog(data) is None:raise ValidationError('The selected template needs reviewed tracking metadata. Prepare its marked workbook first, or explicitly choose historical tracking.')
    return {'mode':'current_template','template_id':template.pk,'template_name':template.name,'revision':template.revision,'version_id':version.pk,'sha256':version.sha256,'catalog':catalog_for_workbook(data)}


def apply_policy(source,policy,sections):
    """Return a filtered catalog plus diagnostics; source definitions stay authoritative."""
    source=deepcopy(source);target=policy['catalog'];notes=[];excluded=0
    allowed={g['group_id']:g for g in target['groups'] if not sections or g['group_id'] in sections}
    incompatible=bool(source.get('family_id') and target.get('family_id') and source['family_id']!=target['family_id'])
    retired=list(source.get('retired_tracking',[]));groups=[];seen=set()
    source['unselected_section_labels']=[g['label_name'] for g in source['groups'] if g.get('label_name')]
    for group in source['groups']:
        if sections and group['group_id'] not in sections:
            retired.extend({'group_id':group['group_id'],'field':f} for f in group['members']);continue
        expected={f['excel_name']:f for f in allowed.get(group['group_id'],{}).get('members',[])}
        retained=[]
        for field in group['members']:
            name=field['excel_name'];current=expected.get(name)
            same=current and all(field.get(k)==current.get(k) for k in ['metric_id','role','unit']) and field.get('dimensions',{})==current.get('dimensions',{})
            if current:seen.add((group['group_id'],name))
            if current and same and not incompatible:retained.append(field)
            else:
                excluded+=1;retired.append({'group_id':group['group_id'],'field':field})
                if current:notes.append({'item':field['label'],'state':'incompatible catalog family' if incompatible else 'incompatible field metadata; excluded'})
        if retained:groups.append(group|{'members':retained})
    for group_id,group in allowed.items():
        for field in group['members']:
            if (group_id,field['excel_name']) not in seen:notes.append({'item':field['label'],'state':'current selected field not registered in source workbook'})
    if incompatible:notes.append({'item':'Workbook tracking catalog','state':'incompatible catalog family; no numeric results included'})
    source['groups']=groups;source['retired_tracking']=retired
    # Attribution entries are kept in shared definitions even if their result group was omitted.
    return source,notes,excluded
