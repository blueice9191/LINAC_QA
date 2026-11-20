"""Freeze a report's source dataset and render simple comparable numeric series."""
from collections import OrderedDict,defaultdict
import json,math
from django.db import transaction
from .models import TrendReportSnapshot
from .services import audit
from .workbook_trend_services import monthly_dataset


def freeze_dataset(completions,sections):
    runs=[];groups=OrderedDict();issues=[];warnings=set()
    for completion in completions:
        record=completion.record;imported=completion.imported;version=imported.revision
        runs.append({'id':record.pk,'label':record.label,'period':record.period.isoformat(),'run_date':record.run_date.isoformat(),
            'editor':record.editor.get_full_name() or record.editor.username,'completion':completion.pk,'import':imported.pk,
            'file_revision':version.pk,'file_number':version.number,'sha256':version.sha256,'mapping':imported.mapping_id,
            'mapping_hash':imported.mapping.sha256,'master_version':record.source_version_id})
        warnings.update(imported.payload.get('warnings',[]))
        for unknown in imported.payload.get('unknown_names',[]):issues.append({'run':record.pk,'item':unknown,'state':'unregistered name; excluded'})
        for group in imported.mapping.catalog['groups']:
            if sections and group['group_id'] not in sections:continue
            target=groups.setdefault(group['group_id'],{'id':group['group_id'],'label':group['display_label'],'status':group.get('status',''),'series':OrderedDict(),'contexts':{}})
            target['label']=group['display_label'];target['status']=group.get('status','')
            context={}
            for key,ref in group.get('report_context',{}).items():
                if not isinstance(ref,dict):continue
                if not ref.get('excel_name'):
                    if key=='machine_identity':context[key]=record.machine.name
                    continue
                result=imported.payload['fields'].get(ref.get('excel_name'),{})
                context[key]=result.get('display','—')
                if result.get('state')!='ok':issues.append({'run':record.pk,'item':f'{group["display_label"]}: {key}','state':result.get('state','missing context')})
            target['contexts'][str(record.pk)]=context
            for field in group['members']:
                signature={'name':field['excel_name'],'metric':field['metric_id'],'dimensions':field.get('dimensions',{}),
                    'unit':field.get('unit'),'role':field['role'],'method':field.get('method_version',group.get('method_version','catalog-'+str(imported.mapping.catalog.get('catalog_version','unknown'))))}
                key=json.dumps(signature,sort_keys=True)
                series=target['series'].setdefault(key,signature|{'label':field['label'],'unit_status':field.get('unit_status',''),'points':{}})
                result=imported.payload['fields'].get(field['excel_name'],{'state':'missing_name','value':None,'display':'—'})
                series['points'][str(record.pk)]={k:result.get(k) for k in ['state','value','display','source','raw']}
                if result['state']!='ok':issues.append({'run':record.pk,'item':field['label'],'state':result['state']})
    for group in groups.values():
        group['series']=list(group['series'].values())
        for series in group['series']:
            for run in runs:
                if str(run['id']) not in series['points']:
                    series['points'][str(run['id'])]={'state':'not_in_mapping','value':None,'display':'—','source':None,'raw':None}
                    issues.append({'run':run['id'],'item':series['label'],'state':'not in compatible mapping'})
    if len({r['master_version'] for r in runs})>1:warnings.add('These runs use different master versions. Review source/configuration changes before interpreting drift.')
    if runs and not groups:warnings.add('No selected section is present in these source mappings.')
    return {'runs':runs,'groups':list(groups.values()),'issues':issues,'warnings':sorted(warnings),
        'rule':'Inclusive QA month; one latest explicitly completed revision per run; repeats separate, no averaging.',
        'machine':{'name':completions[0].record.machine.name} if completions else {}}


@transaction.atomic
def create_report(user,*,machine_id,from_month,to_month,sections):
    # Selection is one SQL snapshot over immutable completion/import/version rows.
    # No machine/record locks are needed; avoiding inverted locks also keeps uploads independent.
    machine,completions=monthly_dataset(user,machine_id=machine_id,from_month=from_month,to_month=to_month)
    payload=freeze_dataset(completions,sections)
    payload['range']={'from':from_month.replace(day=1).isoformat(),'to':to_month.replace(day=1).isoformat()}
    payload['machine']={'name':machine.name,'site':machine.site.name,'serial':machine.serial}
    report=TrendReportSnapshot.objects.create(machine=machine,from_month=from_month.replace(day=1),to_month=to_month.replace(day=1),
        sections=sections,payload=payload,created_by=user)
    audit(user,'workbook_qa.trend_report',f'trend-report:{report.pk}',after={
        'machine':machine.pk,'from':str(report.from_month),'to':str(report.to_month),'runs':[r['id'] for r in payload['runs']],
        'imports':[r['import'] for r in payload['runs']],'sections':sections})
    return report


COLORS=['#147d86','#b36a16','#3c5e9b','#4d5258']


def chart_for(series,runs,period_range=None):
    values=[point['value'] for row in series for point in row['points'].values() if point['state']=='ok' and isinstance(point['value'],(float,int)) and math.isfinite(point['value'])]
    if not values:return None
    low=min(values);high=max(values);pad=(high-low)*.12 if high!=low else max(abs(high)*.05,.05)
    if not math.isfinite(high-low) or not math.isfinite(low-pad) or not math.isfinite(high+pad):return None
    low-=pad;high+=pad;width=760;left=66;right=735;top=22;bottom=218
    # Observations use tagged month + a small repeat offset, never section-specific dates.
    months=sorted({r['period'] for r in runs});counts=defaultdict(int)
    for run in runs:counts[run['period']]+=1
    seen=defaultdict(int);xs={};ticks=[]
    lower=period_range['from'] if period_range else months[0];upper=period_range['to'] if period_range else months[-1]
    first=int(lower[:4])*12+int(lower[5:7]);last=int(upper[:4])*12+int(upper[5:7])
    for run in runs:
        month=run['period'];index=int(month[:4])*12+int(month[5:7])-first
        center=(left+right)/2 if first==last else left+30+(right-left-60)*index/(last-first)
        ordinal=seen[month];seen[month]+=1
        offset=(ordinal-(counts[month]-1)/2)*min(12,40/max(counts[month],1))
        xs[str(run['id'])]=round(center+offset,2)
    step=max(1,math.ceil((last-first)/10));tick_months=sorted(set(list(range(first,last+1,step))+[last]))
    for absolute in tick_months:
        index=absolute-first
        center=(left+right)/2 if first==last else left+30+(right-left-60)*index/(last-first)
        year,month=divmod(absolute-1,12)
        ticks.append({'x':round(center,2),'label':f'{year:04d}-{month+1:02d}'})
    lines=[]
    for i,row in enumerate(series):
        paths=[];segment=[];dots=[]
        for run in runs:
            point=row['points'][str(run['id'])];value=point['value']
            if point['state']=='ok' and isinstance(value,(float,int)):
                x=xs[str(run['id'])];y=round(bottom-(value-low)/(high-low)*(bottom-top),2)
                segment.append(f'{x},{y}');dots.append({'x':x,'y':y,'title':f'{run["period"][:7]} · {run["label"]}: {point["display"]} {row["unit"] or ""}'})
            else:
                if segment:paths.append(' '.join(segment));segment=[]
        if segment:paths.append(' '.join(segment))
        lines.append({'label':row['label'],'color':COLORS[i%len(COLORS)],'paths':paths,'dots':dots})
    yticks=[{'y':round(top+(bottom-top)*i/4,2),'label':format(high-(high-low)*i/4,'.6g')} for i in range(5)]
    return {'lines':lines,'yticks':yticks,'xticks':ticks,'unit':series[0]['unit'] or 'value','width':width}


def present_report(payload):
    runs=payload['runs'];presented=[]
    for group in payload['groups']:
        buckets=OrderedDict();tables=[]
        for row in group['series']:
            if row['role']=='numeric measurement':
                bucket=(row['dimensions'].get('energy_id','All measured settings'),row['unit'],row['method'])
                buckets.setdefault(bucket,[]).append(row)
            tables.append(row|{'cells':[row['points'][str(run['id'])] for run in runs]})
        charts=[]
        for (energy,unit,method),rows in buckets.items():
            for offset in range(0,len(rows),4):
                chart=chart_for(rows[offset:offset+4],runs,payload.get('range'))
                if chart:charts.append(chart|{'label':energy,'method':method})
        contexts=[{'run':run,'date':group['contexts'].get(str(run['id']),{}).get('measurement_date','—'),
            'physicist':group['contexts'].get(str(run['id']),{}).get('performed_by','—')} for run in runs]
        batches=[{'runs':runs[i:i+4],'rows':[row|{'cells':row['cells'][i:i+4]} for row in tables]} for i in range(0,len(runs),4)]
        presented.append(group|{'charts':charts,'tables':tables,'batches':batches,'context_rows':contexts})
    return presented
