"""Freeze a report's source dataset and render simple comparable numeric series."""
from collections import OrderedDict,defaultdict
import json,math
from hashlib import sha256
from django.db import transaction
from .models import TrendReportSnapshot
from .services import audit


def freeze_dataset(observations,sections):
    runs=[];groups=OrderedDict();issues=[];warnings=set()
    for observation in observations:
        record=observation.record;source=observation.source;catalog=source.catalog;result_payload=source.payload
        runs.append({'id':record.pk,'label':record.label,'period':record.period.isoformat(),'run_date':record.run_date.isoformat(),
            'editor':record.editor.get_full_name() or record.editor.username,'sha256':source.sha256,
            'mapping_hash':sha256(json.dumps(catalog,sort_keys=True).encode()).hexdigest(),
            'master_version':record.source_version_id,'saved_source':source.pk})
        warnings.update(result_payload.get('warnings',[]))
        for unknown in result_payload.get('unknown_names',[]):issues.append({'run':record.pk,'item':unknown,'state':'unregistered name; excluded'})
        for group in catalog['groups']:
            if sections and group['group_id'] not in sections:continue
            target=groups.setdefault(group['group_id'],{'id':group['group_id'],'label':group['display_label'],'status':group.get('status',''),'series':OrderedDict(),'contexts':{}})
            target['label']=group['display_label'];target['status']=group.get('status','')
            context={}
            for key,ref in group.get('report_context',{}).items():
                if not isinstance(ref,dict):continue
                if not ref.get('excel_name'):
                    if key=='machine_identity':context[key]=record.machine.name
                    continue
                result=result_payload['fields'].get(ref.get('excel_name'),{})
                context[key]=result.get('display','—')
                if result.get('state')!='ok':issues.append({'run':record.pk,'item':f'{group["display_label"]}: {key}','state':result.get('state','missing context')})
            target['contexts'][str(record.pk)]=context
            for field in group['members']:
                signature={'name':field['excel_name'],'metric':field['metric_id'],'dimensions':field.get('dimensions',{}),
                    'unit':field.get('unit'),'role':field['role'],'method':field.get('method_version',group.get('method_version','catalog-'+str(catalog.get('catalog_version','unknown'))))}
                key=json.dumps(signature,sort_keys=True)
                series=target['series'].setdefault(key,signature|{'label':field['label'],'unit_status':field.get('unit_status',''),'points':{}})
                result=result_payload['fields'].get(field['excel_name'],{'state':'missing_name','value':None,'display':'—'})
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
        'rule':'Inclusive QA month; saved workbook per run; repeats separate, no averaging.',
        'machine':{'name':observations[0].record.machine.name} if observations else {}}


def create_report(user,*,machine_id,from_month,to_month,sections,included_runs=None,use_current_tracking=True,tracking_template=None):
    from datetime import date
    from hashlib import sha256
    from types import SimpleNamespace as N
    import uuid
    from django.core.exceptions import ValidationError
    from .models import Machine,WorkbookQARecord,SavedReportSource
    from .workbook_qa_services import require_regular,stable_working_bytes
    from .workbook_trend_services import authorize_history_machine
    from .workbook_services import private_path
    from .workbook_extraction import catalog_for_workbook,extract_saved
    from .workbook_import_services import identity_matches
    machine=Machine.objects.select_related('site').get(pk=machine_id);authorize_history_machine(user,machine)
    if not isinstance(from_month,date) or not isinstance(to_month,date):raise ValidationError('Choose a month range.')
    lower=from_month.replace(day=1);upper=to_month.replace(day=1)
    if lower>upper:raise ValidationError('From month must be on or before To month.')
    written=[];observations=[];skipped=[];tracking_issues=[];excluded_fields=0;policy={'mode':'historical_workbooks'}
    try:
        with transaction.atomic():
            Machine.objects.select_for_update().get(pk=machine.pk)
            if use_current_tracking:
                from .report_tracking import capture_policy,apply_policy
                policy=capture_policy(user,machine,tracking_template,written)
            records=WorkbookQARecord.objects.filter(machine=machine,frequency='monthly',period__gte=lower,period__lte=upper).select_related('machine__site','editor','source_version').order_by('period','run_date','pk')
            candidates=list(records)
            selected={r.pk for r in candidates} if included_runs is None else set(included_runs)
            if not selected.issubset({r.pk for r in candidates}):raise ValidationError('Selected workbooks must belong to this linac and month range. Refresh the workbook list.')
            for record in candidates:
                if record.pk not in selected:continue
                if not record.working_path:
                    skipped.append(f'{record.label}: archived run has no working file. See its retained report.');continue
                data,stat=stable_working_bytes(record);digest=sha256(data).hexdigest()
                if digest==record.initial_sha256 and stat.st_mtime_ns==record.initial_mtime_ns and not hasattr(record,'historical_import'):
                    skipped.append(f'{record.label}: untouched template copy excluded. Save performed QA in Excel first.');continue
                catalog=catalog_for_workbook(data)
                if use_current_tracking:
                    catalog,diagnostics,count=apply_policy(catalog,policy,sections);excluded_fields+=count
                    tracking_issues.extend({'run':record.pk,**issue} for issue in diagnostics)
                result=extract_saved(data,catalog)
                identity=next((result['fields'].get(f['excel_name']) for f in catalog.get('shared_worksheet_context',[]) if f.get('metric_id')=='machine_identity'),None)
                if identity and identity['state']=='ok' and not identity_matches(machine.serial,identity['value']):
                    skipped.append(f'{record.label}: machine identity mismatch; excluded.');continue
                relative=f'_History/ReportSources/{uuid.uuid4().hex}.xlsx';path=private_path(relative)
                path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data);written.append(path)
                source=SavedReportSource.objects.create(record=record,relative_path=relative,sha256=digest,size=len(data),catalog=catalog,payload=result,created_by=user)
                observations.append(N(record=record,source=source))
            payload=freeze_dataset(observations,sections);payload['warnings']+=skipped
            payload['issues']+=tracking_issues
            payload['tracking_policy']=policy|{'excluded_field_observations':excluded_fields}
            if use_current_tracking:payload['warnings'].append(f'Current template tracking applied: {policy["template_name"]}, revision {policy["revision"]}. {excluded_fields} source field observations excluded by selection or incompatibility.')
            payload['rule']='Inclusive QA month; each saved working spreadsheet is a separate run. Untouched template copies excluded. No averaging.'
            payload['selection']={'included':sorted(selected),'excluded':[r.pk for r in candidates if r.pk not in selected]}
            payload['range']={'from':lower.isoformat(),'to':upper.isoformat()}
            payload['machine']={'name':machine.name,'site':machine.site.name,'serial':machine.serial}
            payload['warnings'].append('Only saved Excel values are read. Formula-cache freshness and clinical correctness are not independently established.')
            report=TrendReportSnapshot.objects.create(machine=machine,from_month=lower,to_month=upper,sections=sections,payload=payload,renderer_version='saved-workbook-v3-tracking',created_by=user)
            audit(user,'workbook_qa.trend_report',f'trend-report:{report.pk}',after={'machine':machine.pk,'runs':[r['id'] for r in payload['runs']],'sections':sections,'tracking_mode':policy['mode'],'tracking_template':policy.get('template_id')})
            return report
    except Exception:
        for path in written:path.unlink(missing_ok=True)
        raise


COLORS=['#147d86','#b36a16','#3c5e9b','#4d5258']


DISPLAY_METRICS={'normalized_output':('ratio',2,1),'monthly_pdd_ratio':('%',1,100),'pdd_shift':(None,2,1)}


def display_policy(series):
    policies={DISPLAY_METRICS.get(row.get('metric')) for row in series}
    return next(iter(policies)) if len(policies)==1 else None


def numeric_display(value,policy):
    if not policy:return format(value,'.6g')
    unit,digits,scale=policy
    return f'{value*scale:.{digits}f}'+('%' if unit=='%' else '')


def axis_ticks(values,policy,output=False):
    low=min(values+[1.] if output else values);high=max(values+[1.] if output else values)
    pad=(high-low)*.12 if high!=low else (2*10**(-policy[1])/policy[2] if policy else max(abs(high)*.05,.05))
    if not all(math.isfinite(v) for v in [high-low,low-pad,high+pad]):return None
    if policy:
        quantum=10**(-policy[1])/policy[2]
        step=max(quantum,math.ceil(((high-low+2*pad)/4)/quantum)*quantum)
        lo=math.floor((low-pad)/step)*step;hi=math.ceil((high+pad)/step)*step
        ticks=[lo+i*step for i in range(round((hi-lo)/step)+1)]
        if output:
            # Anchor the grid on exactly 1.00, keeping the reference and unique labels.
            ticks=[1.+i*step for i in range(math.floor((low-pad-1)/step),math.ceil((high+pad-1)/step)+1)]
        return ticks[0],ticks[-1],ticks
    return low-pad,high+pad,[high+pad-(high-low+2*pad)*i/4 for i in range(5)]


def compact_tables(group,runs):
    if not any(row.get('metric') in DISPLAY_METRICS for row in group['series']):return []
    buckets=OrderedDict()
    for row in group['series']:
        dimensions=dict(row['dimensions']);energy=dimensions.pop('energy_id',None)
        if not energy:continue
        key=(row['metric'],row['unit'],row['method'],json.dumps(dimensions,sort_keys=True))
        buckets.setdefault(key,[]).append(row)
    tables=[]
    for (metric,unit,method,dimensions),rows in buckets.items():
        # Duplicate dimensions cannot be silently collapsed into one energy cell.
        energies=list(dict.fromkeys(row['dimensions']['energy_id'] for row in rows))
        for offset in range(max(sum(r['dimensions']['energy_id']==e for r in rows) for e in energies)):
            selected={e:[r for r in rows if r['dimensions']['energy_id']==e][offset] for e in energies if len([r for r in rows if r['dimensions']['energy_id']==e])>offset}
            rendered=[]
            for run in runs:
                cells=[]
                for energy in energies:
                    row=selected.get(energy);point=row['points'][str(run['id'])] if row else {'state':'not_in_mapping','display':'—'}
                    cell=dict(point);value=point.get('value');policy=('ratio',3,1) if metric=='normalized_output' else DISPLAY_METRICS.get(metric)
                    if point['state']=='ok' and isinstance(value,(int,float)) and math.isfinite(value) and policy:cell['display']=numeric_display(value,policy)
                    cells.append(cell)
                rendered.append({'month':run['period'][5:7]+'_'+run['period'][:4],'label':run['label'],'cells':cells})
            tables.append({'label':rows[0]['label'].split(' · ')[0] if metric=='outcome' else metric.replace('_',' ').capitalize(),'unit':('%' if metric=='monthly_pdd_ratio' else unit) or 'recorded outcome','method':method,'energies':energies,'rows':rendered})
    return tables


def chart_for(series,runs,period_range=None):
    values=[point['value'] for row in series for point in row['points'].values() if point['state']=='ok' and isinstance(point['value'],(float,int)) and math.isfinite(point['value'])]
    if not values:return None
    policy=display_policy(series);axis=axis_ticks(values,policy,all(r.get('metric')=='normalized_output' for r in series))
    if axis is None:return None
    low,high,tick_values=axis;width=760;left=66;right=735;top=22;bottom=218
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
            if point['state']=='ok' and isinstance(value,(float,int)) and math.isfinite(value):
                x=xs[str(run['id'])];y=round(bottom-(value-low)/(high-low)*(bottom-top),2)
                segment.append(f'{x},{y}');dots.append({'x':x,'y':y,'title':f'{run["period"][:7]} · {run["label"]}: {point["display"]} {row["unit"] or ""}'})
            else:
                if segment:paths.append(' '.join(segment));segment=[]
        if segment:paths.append(' '.join(segment))
        lines.append({'label':row['label'],'color':COLORS[i%len(COLORS)],'paths':paths,'dots':dots})
    yticks=[{'y':round(bottom-(value-low)/(high-low)*(bottom-top),2),'label':numeric_display(value,policy)} for value in tick_values]
    return {'lines':lines,'yticks':yticks,'xticks':ticks,'unit':(policy[0] if policy and policy[0] else series[0]['unit']) or 'value','width':width}


def present_report(payload):
    runs=payload['runs'];presented=[]
    for group in payload['groups']:
        buckets=OrderedDict();tables=[]
        for row in group['series']:
            if row['role']=='numeric measurement':
                bucket=(row['dimensions'].get('energy_id','All measured settings'),row['unit'],row['method'],row.get('metric'))
                buckets.setdefault(bucket,[]).append(row)
            tables.append(row|{'cells':[row['points'][str(run['id'])] for run in runs]})
        charts=[]
        for (energy,unit,method,metric),rows in buckets.items():
            for offset in range(0,len(rows),4):
                chart=chart_for(rows[offset:offset+4],runs,payload.get('range'))
                if chart:charts.append(chart|{'label':energy,'method':method})
        contexts=[{'run':run,'date':group['contexts'].get(str(run['id']),{}).get('measurement_date','—'),
            'physicist':group['contexts'].get(str(run['id']),{}).get('performed_by','—')} for run in runs]
        batches=[{'runs':runs[i:i+4],'rows':[row|{'cells':row['cells'][i:i+4]} for row in tables]} for i in range(0,len(runs),4)]
        presented.append(group|{'charts':charts,'tables':tables,'batches':batches,'context_rows':contexts,'compact_tables':compact_tables(group,runs)})
    return presented
