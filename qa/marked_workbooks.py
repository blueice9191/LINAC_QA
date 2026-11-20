"""Prepare user-selected fills through narrow OOXML edits, preserving native parts."""
from copy import deepcopy
from collections import Counter,defaultdict
from hashlib import sha256
from io import BytesIO
import json,posixpath,re,uuid
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape,quoteattr
from zipfile import ZipFile
from django.core.exceptions import ValidationError
from .workbook_extraction import NS,RID,REFERENCE,read_xml,catalog_fields
from .workbook_services import validate_workbook

CATALOG_NS='urn:linac-qa:workbook-catalog:v1'
CATALOG_PART='customXml/qaCatalog.xml'
ROLES=('numeric measurement','recorded outcome','supporting context')


def address(value):
    match=re.fullmatch(r'([A-Z]+)([1-9][0-9]*)',value)
    if not match:raise ValidationError('Invalid selected cell address.')
    column=0
    for letter in match[1]:column=column*26+ord(letter)-64
    return column,int(match[2])


def heading(text,fallback='Section'):
    text=re.sub(r'\s+',' ',str(text)).strip()
    match=re.match(r'^(?:(?:part|section)\s+)?([A-Z])(?:\s*(\d+)(?:\s*\.\s*(\d+))?|\s*\.\s*(\d+))?(?=[\s.:)]|$)[\s.:)]*',text,re.I)
    if match:
        code=match[1].upper()+(match[2] or match[4] or '')+('_'+match[3] if match[3] else '')
        text=text[match.end():]
    else:code=fallback
    title=re.split(r'\s*:\s*|\s+[—–]\s+|\.\s+(?=To\b|This\b|The\b)',text,1)[0].strip(' .:-')
    for wrong,right in [('Allignment','Alignment'),('Fied SizeTest','Field Size Test'),('Agerage','Average')]:title=title.replace(wrong,right)
    return code,(title or code)[:140]


def embedded_catalog(data):
    with ZipFile(BytesIO(data)) as archive:
        matches=[]
        for relation in read_xml(archive,'xl/_rels/workbook.xml.rels'):
            if relation.get('Type','').endswith('/customXml'):
                if relation.get('TargetMode')=='External':continue
                target=posixpath.normpath('xl/'+relation.get('Target',''))
                if relation.get('Target','').startswith('/'):target=relation.get('Target').lstrip('/')
                if target not in archive.namelist():raise ValidationError('A workbook catalog relationship is broken.')
                raw=archive.read(target)
                if len(raw)>5*1024*1024:raise ValidationError('Workbook catalog is too large.')
                root=read_xml(archive,target)
                if root.tag=='{'+CATALOG_NS+'}catalog':matches.append(root)
        if len(matches)>1:raise ValidationError('Workbook contains conflicting QA catalogs.')
        if not matches:return None
        try:catalog=json.loads(matches[0].text or '')
        except (ValueError,TypeError,RecursionError) as exc:raise ValidationError('Workbook catalog is not readable.') from exc
        validate_catalog(catalog)
        return catalog


def validate_catalog(catalog):
    try:
        if catalog['workbook_catalog_version']!=1 or not isinstance(catalog['groups'],list) or len(catalog['groups'])>200:raise ValueError()
        if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',catalog['family_id']):raise ValueError()
        fields=catalog_fields(catalog)
        if len(fields)>5000:raise ValueError()
        group_ids=[g['group_id'] for g in catalog['groups']]
        if len(set(group_ids))!=len(group_ids):raise ValueError()
        for g in catalog['groups']:
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,180}',g['group_id']):raise ValueError()
            if not isinstance(g['display_label'],str) or len(g['display_label'])>180:raise ValueError()
            if g.get('label_name') and not re.fullmatch(r'QA_Monthly_[A-Za-z0-9_]+_Label',g['label_name']):raise ValueError()
            if not re.fullmatch(r'[A-Za-z0-9_]{1,80}',g['naming_section']):raise ValueError()
            if not isinstance(g.get('report_context',{}),dict):raise ValueError()
            if not isinstance(g.get('method_version',''),str) or len(g.get('method_version',''))>100:raise ValueError()
        for f in fields:
            if not re.fullmatch(r'QA_Monthly_[A-Za-z0-9_]+_[0-9]{4,}',f['excel_name']):raise ValueError()
            if f['role'] not in ROLES or not isinstance(f['label'],str) or len(f['label'])>180:raise ValueError()
            if not isinstance(f['metric_id'],str) or len(f['metric_id'])>180:raise ValueError()
            if f.get('unit') is not None and (not isinstance(f['unit'],str) or len(f['unit'])>80):raise ValueError()
            dimensions=f.get('dimensions',{})
            if not isinstance(dimensions,dict) or len(json.dumps(dimensions,allow_nan=False))>2000:raise ValueError()
            if any(not isinstance(k,str) or not isinstance(v,(str,int,float,bool,type(None))) for k,v in dimensions.items()):raise ValueError()
        known={f['excel_name'] for f in fields}
        for g in catalog['groups']:
            for ref in g.get('report_context',{}).values():
                if isinstance(ref,dict) and ref.get('excel_name') and ref['excel_name'] not in known:raise ValueError()
    except (KeyError,TypeError,ValueError,AttributeError) as exc:raise ValidationError('Unsupported or inconsistent workbook QA catalog.') from exc


def package_data(data):
    with ZipFile(BytesIO(data)) as z:
        book=read_xml(z,'xl/workbook.xml');rels={r.get('Id'):r.get('Target') for r in read_xml(z,'xl/_rels/workbook.xml.rels')}
        styles=read_xml(z,'xl/styles.xml');fills=list(styles.find('s:fills',NS));xfs=list(styles.find('s:cellXfs',NS))
        marked_styles={}
        for index,xf in enumerate(xfs):
            fill=fills[int(xf.get('fillId','0'))];pattern=fill.find('s:patternFill',NS)
            color=pattern.find('s:fgColor',NS) if pattern is not None else None
            rgb=color.get('rgb','').upper()[-6:] if color is not None else ''
            if pattern is not None and pattern.get('patternType')=='solid' and rgb in ('7030A0','FF0000'):marked_styles[index]=rgb
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            strings=[''.join(t.text or '' for t in list(si.findall('s:t',NS))+list(si.findall('s:r/s:t',NS))) for si in read_xml(z,'xl/sharedStrings.xml').findall('s:si',NS)]
        def cell_text(cell):
            if cell is None:return ''
            v=cell.find('s:v',NS);raw=v.text if v is not None else ''
            if cell.get('t')=='s':return strings[int(raw)]
            if cell.get('t')=='inlineStr':return ''.join(cell.find('s:is',NS).itertext()) if cell.find('s:is',NS) is not None else ''
            return raw or ''
        sheets=[]
        for s in book.findall('s:sheets/s:sheet',NS):
            target=rels[s.get(RID)];path=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            tree=read_xml(z,path);cells={c.get('r'):c for c in tree.findall('.//s:sheetData/s:row/s:c',NS)}
            merges=[]
            for m in tree.findall('s:mergeCells/s:mergeCell',NS):
                ends=m.get('ref').split(':');merges.append((ends[0],address(ends[0]),address(ends[-1])))
            selected={'7030A0':set(),'FF0000':set()};positions={}
            for ref,c in cells.items():
                style=int(c.get('s','0'))
                if style not in marked_styles:continue
                x,y=address(ref);anchor=ref
                for first,(x1,y1),(x2,y2) in merges:
                    if x1<=x<=x2 and y1<=y<=y2:anchor=first;break
                selected[marked_styles[style]].add(anchor);positions[ref]=style
            sheets.append({'name':s.get('name'),'path':path,'cells':cells,'selected':selected,'positions':positions,'text':{r:cell_text(c) for r,c in cells.items()}})
        names={};bindings={};at=defaultdict(list)
        for n in book.findall('s:definedNames/s:definedName',NS):
            if n.get('localSheetId') is not None and n.get('name','').startswith('QA_Monthly_'):raise ValidationError('Resolve worksheet-local QA names before preparation.')
            name=n.get('name');names[name]=n.text
            match=REFERENCE.fullmatch((n.text or '').strip())
            if match:
                binding=((match[1] or match[2]).replace("''","'"),match[3].upper()+match[4]);bindings[name]=binding;at[binding].append(name)
        return sheets,names,bindings,at


def scan_marked(data):
    validate_workbook(data,'source.xlsx')
    from .workbook_extraction import current_catalog
    previous=embedded_catalog(data);legacy=current_catalog()
    base=previous or legacy;known={f['excel_name']:f for f in catalog_fields(base)}
    old_groups={f['excel_name']:g for g in base['groups'] for f in g['members']}
    sheets,names,bindings,at=package_data(data)
    for name in names:
        if name.startswith('QA_Monthly_') and name in known and name not in bindings:raise ValidationError(f'Repair broken tracking name {name} before preparation.')
    used={n.casefold() for n in names};high=defaultdict(int)
    for n in names:
        m=re.fullmatch(r'QA_Monthly_(.+)_([0-9]{4,})',n)
        if m:high[m[1]]=max(high[m[1]],int(m[2]))
    def allocate(section):
        while True:
            high[section]+=1;name=f'QA_Monthly_{section}_{high[section]:04d}'
            if name.casefold() not in used:used.add(name.casefold());return name
    family=previous.get('family_id') if previous else uuid.uuid5(uuid.NAMESPACE_URL,json.dumps({
        'qa_names':sorted(n for n in names if re.fullmatch(r'QA_Monthly_.+_[0-9]{4,}',n)),
        'headings':[(s['name'],s['text'].get(ref,'')) for s in sheets for ref in sorted(s['selected']['FF0000'])]},sort_keys=True)).hex
    plan={'source_sha256':sha256(data).hexdigest(),'family_id':family,'sections':[],'fields':[],'warnings':[],
        'marked_positions':{},'new_names':{},'existing_count':sum(n.startswith('QA_Monthly_') for n in names)}
    section_codes=set();legacy_group_used=set()
    for si,sheet in enumerate(sheets,1):
        reds=set(sheet['selected']['FF0000']);purple=set(sheet['selected']['7030A0'])
        for name,binding in bindings.items():
            if binding[0]!=sheet['name']:continue
            if re.fullmatch(r'QA_Monthly_.+_[0-9]{4,}',name):purple.add(binding[1])
            elif re.fullmatch(r'QA_Monthly_.+_Label',name):reds.add(binding[1])
        if previous:
            for g in previous['groups']:
                if g.get('label_name') in bindings and bindings[g['label_name']][0]==sheet['name']:reds.add(bindings[g['label_name']][1])
            for name in known:
                if name in bindings and bindings[name][0]==sheet['name']:purple.add(bindings[name][1])
        if not reds and not purple:continue
        if not reds:raise ValidationError(f'Mark section headings red on {sheet["name"]} before preparing its tracked fields.')
        sections=[]
        for ri,ref in enumerate(sorted(reds,key=lambda r:(address(r)[1],address(r)[0])),1):
            code,label=heading(sheet['text'].get(ref,''),f'S{si}_Section{ri}')
            if code in section_codes:
                plan['warnings'].append(f'Repeated section code {code}; scoped to worksheet {si}.');code+=f'_S{si}'
            section_codes.add(code)
            existing_label=next((n for n in at[(sheet['name'],ref)] if re.fullmatch(r'QA_Monthly_.+_Label',n)),None)
            label_name=existing_label or f'QA_Monthly_{code}_Label'
            if not existing_label and label_name.casefold() in used:raise ValidationError(f'Section label name {label_name} already refers to another cell.')
            used.add(label_name.casefold())
            if not existing_label:plan['new_names'][label_name]={'sheet':sheet['name'],'cell':ref}
            sections.append({'code':code,'label':label,'label_name':label_name,'sheet':sheet['name'],'cell':ref,'row':address(ref)[1],
                'group_id':None,'previous_group':None,'source_heading':sheet['text'].get(ref,'')})
        metadata=[]
        for ref in sorted(purple,key=lambda r:(address(r)[1],address(r)[0])):
            col,row=address(ref);value=sheet['text'].get(ref,'');cell=sheet['cells'].get(ref)
            existing=[n for n in at[(sheet['name'],ref)] if re.fullmatch(r'QA_Monthly_.+_[0-9]{4,}',n)]
            if len(existing)>1:raise ValidationError(f'Multiple tracking identities bind {sheet["name"]} {ref}.')
            name=existing[0] if existing else None;old=deepcopy(known.get(name)) if name else None
            left=[(address(r)[0],t) for r,t in sheet['text'].items() if t and address(r)[1]==row and address(r)[0]<col and sheet['cells'][r].get('t') in ('s','str','inlineStr')]
            row_label=max(left,default=(0,''))[1].strip()
            section=next((s for s in reversed(sections) if s['row']<=row),None)
            meta_metric=old.get('metric_id') if old and old['role']=='supporting context' else None
            if not meta_metric:
                if re.fullmatch(r'\s*(?:measurement\s+)?date\s*:?\s*',row_label,re.I):meta_metric='measurement_date'
                elif re.fullmatch(r'\s*(?:physicist|performed by|operator)\s*:?\s*',row_label,re.I):meta_metric='recorded_physicist'
                elif re.fullmatch(r'\s*(?:machine|linac)\s*:?\s*',row_label,re.I):meta_metric='machine_identity'
            if not section and not meta_metric:raise ValidationError(f'{sheet["name"]} {ref} is before its first red heading; mark a section or metadata label.')
            sheet_code=re.match(r'^([A-Z])\.',sheet['name'])
            namespace=(sheet_code[1] if sheet_code else f'S{si}')+'_META' if meta_metric else section['code']
            if not name:
                name=allocate(namespace);plan['new_names'][name]={'sheet':sheet['name'],'cell':ref}
            if old and not meta_metric:
                old_group=old_groups.get(name);tokens=lambda t:set(re.findall(r'[a-z]{3,}',t.casefold()))-{'test','tests','monthly','check','and','constancy'}
                prior_title=heading(old_group['source_heading'])[1] if old_group and old_group.get('source_heading') else old_group['display_label'] if old_group else ''
                compatible=old_group and bool(tokens(prior_title)&tokens(section['label']))
                if compatible:
                    if not section['group_id'] and old_group['group_id'] not in legacy_group_used:
                        section['group_id']=old_group['group_id'];section['previous_group']=deepcopy(old_group);legacy_group_used.add(old_group['group_id'])
                else:
                    if old_group and previous:
                        section['group_id']=old_group['group_id'][:160]+'.r'+sha256(section['source_heading'].encode()).hexdigest()[:8]
                    old=None;plan['warnings'].append(f'{name}: section meaning changed or is uncertain; review its metadata.')
            if old:field=old
            else:
                role='supporting context' if meta_metric else 'recorded outcome' if value.strip().casefold() in ('pass','fail','yes','no','n/a','not applicable') else 'numeric measurement'
                unit_match=re.search(r'\((mm|cm|%|MU|ratio|deg)\)',row_label,re.I)
                unit=unit_match[1] if unit_match else None
                headers=[(address(r)[1],t) for r,t in sheet['text'].items() if t and r not in purple and address(r)[0]==col and address(r)[1]<row and sheet['cells'][r].get('t') in ('s','str','inlineStr')]
                header=max(headers,default=(0,''))[1]
                label={'measurement_date':'Measurement date','recorded_physicist':'Recorded physicist','machine_identity':'Machine identity'}.get(meta_metric) or row_label or header or f'{sheet["name"]} {ref}'
                if role=='recorded outcome' and header.strip().casefold() in ('pass?','pass','result'):label+=' — recorded outcome'
                label=re.sub(r'\s+',' ',label).strip().replace('Agerage','Average')[:180]
                dimensions={}
                energy=re.fullmatch(r'(\d+)\s*(?:e|mev)',row_label,re.I)
                if energy:dimensions={'energy_id':f'electron.{energy[1]}mev'}
                field={'excel_name':name,'label':label,'metric_id':meta_metric or 'field.'+name,'role':role,'unit':unit,
                    'unit_status':'explicit worksheet label' if unit else 'not applicable' if role!='numeric measurement' else 'unconfirmed; review',
                    'dimensions':dimensions,'missing_policy':'preserve blank/error; never infer zero or PASS'}
            item={'name':name,'sheet':sheet['name'],'cell':ref,'section':None if meta_metric else section['code'],'existing':bool(existing),'needs_review':old is None,'field':field}
            plan['fields'].append(item)
            if meta_metric:metadata.append(item)
        for section in sections:
            section['group_id']=section['group_id'] or f'monthly.{family}.{section["code"]}'
            section['report_context']={'machine_identity':{'source':'platform QA record linac'}}
            for item in metadata:
                key={'measurement_date':'measurement_date','recorded_physicist':'performed_by','machine_identity':'machine_identity'}.get(item['field']['metric_id'])
                if key:
                    if key in section['report_context'] and section['report_context'][key].get('excel_name'):
                        plan['warnings'].append(f'{sheet["name"]} {item["cell"]}: additional marked {key}; attribution keeps the first selected cell.')
                    else:section['report_context'][key]={'excel_name':item['name']}
            plan['sections'].append(section)
        plan['marked_positions'][sheet['path']]=sheet['positions']
    if not plan['sections']:raise ValidationError('No solid red section headings were found.')
    plan['counts']={'sections':len(plan['sections']),'fields':len(plan['fields']),'new_fields':sum(not f['existing'] for f in plan['fields']),
        'preserved_fields':sum(f['existing'] for f in plan['fields'])}
    plan['warnings']=list(dict.fromkeys(plan['warnings']))
    if len(plan['fields'])>5000:raise ValidationError('Too many marked fields for one template.')
    return plan


def catalog_from_plan(plan):
    catalog={'workbook_catalog_version':1,'catalog_version':3,'family_id':plan['family_id'],
        'status':'Workbook-marked template metadata; review meanings and units.','shared_worksheet_context':[], 'groups':[]}
    for item in plan['fields']:
        if item['section'] is None:catalog['shared_worksheet_context'].append(deepcopy(item['field']))
    for section in plan['sections']:
        previous=section.get('previous_group') or {}
        catalog['groups'].append({'group_id':section['group_id'],'display_label':section['code']+' · '+section['label'],
            'status':'User-reviewed workbook section metadata' if plan.get('review_confirmed') else 'Generated workbook section metadata; review proposed fields','naming_section':section['code'],
            'source_sheet':section['sheet'],'label_name':section['label_name'],'short_label':section['label'],
            'source_heading':section.get('source_heading',''),
            'members':[deepcopy(f['field']) for f in plan['fields'] if f['sheet']==section['sheet'] and f['section']==section['code']],
            'report_context':deepcopy(section['report_context']),'method_version':previous.get('method_version','catalog-'+str(2 if section.get('previous_group') else 3)),
            'notes':[]})
    validate_catalog(catalog)
    return catalog


def exclude_new_fields(plan,bindings):
    plan=deepcopy(plan);removed=[]
    for item in plan['fields']:
        if (item['sheet'],item['cell']) in bindings:
            if item['existing']:raise ValidationError('Existing tracking identities cannot be removed by clearing a preparation selection.')
            removed.append(item['name'])
    plan['fields']=[f for f in plan['fields'] if f['name'] not in removed]
    for name in removed:plan['new_names'].pop(name,None)
    for section in plan['sections']:
        for key,ref in list(section['report_context'].items()):
            if ref.get('excel_name') in removed:section['report_context'].pop(key)
    plan['warnings']=[w for w in plan['warnings'] if not any(f'{sheet} {cell}:' in w for sheet,cell in bindings)]
    plan['counts'].update(fields=len(plan['fields']),new_fields=sum(not f['existing'] for f in plan['fields']))
    plan['excluded_new_fields']=removed
    return plan


def append_xml(raw,container,addition,child_before=None):
    text=raw.decode('utf-8')
    end=re.search(r'</((?:\w+:)?'+container+r')\s*>',text)
    if not end:
        empty=re.search(r'<((?:\w+:)?'+container+r')\b([^>]*)/\s*>',text)
        if not empty:raise ValidationError('Unsupported workbook XML container: '+container)
        prefix=empty[1][:-len(container)]
        if prefix:addition=re.sub(r'<(/?)([A-Za-z][\w-]*)(?=[\s/>])',lambda m:'<'+m[1]+prefix+m[2],addition)
        return (text[:empty.start()]+'<'+empty[1]+empty[2]+'>'+addition+'</'+empty[1]+'>'+text[empty.end():]).encode('utf-8')
    prefix=end[1][:-len(container)]
    if prefix:addition=re.sub(r'<(/?)([A-Za-z][\w-]*)(?=[\s/>])',lambda m:'<'+m[1]+prefix+m[2],addition)
    return (text[:end.start()]+addition+text[end.start():]).encode('utf-8')


def build_prepared(data,plan):
    if sha256(data).hexdigest()!=plan['source_sha256']:raise ValidationError('The uploaded source changed after preview.')
    catalog=catalog_from_plan(plan)
    changes={};new_parts={}
    with ZipFile(BytesIO(data)) as original:
        raw=original.read('xl/workbook.xml');text=raw.decode('utf-8')
        prefix=re.search(r'<((?:\w+:)?)workbook\b',text)[1]
        additions=[]
        for name,binding in plan['new_names'].items():
            if not re.fullmatch(r'QA_Monthly_[A-Za-z0-9_]+_(?:Label|[0-9]{4,})',name):raise ValidationError('Invalid proposed Excel name.')
            col,row=re.fullmatch(r'([A-Z]+)([0-9]+)',binding['cell']).groups()
            reference="'"+binding['sheet'].replace("'","''")+"'!$"+col+'$'+row
            additions.append(f'<{prefix}definedName name={quoteattr(name)}>'+escape(reference)+f'</{prefix}definedName>')
        payload=''.join(additions)
        if re.search(r'</(?:\w+:)?definedNames\s*>',text):
            text=re.sub(r'</((?:\w+:)?definedNames)\s*>',lambda m:payload+m[0],text,count=1)
        elif re.search(r'<(?:\w+:)?definedNames\s*/>',text):
            text=re.sub(r'<(?:\w+:)?definedNames\s*/>',f'<{prefix}definedNames>{payload}</{prefix}definedNames>',text,count=1)
        else:
            block=f'<{prefix}definedNames>{payload}</{prefix}definedNames>'
            at=re.search(r'<(?:\w+:)?calcPr\b|</(?:\w+:)?workbook\s*>',text)
            if not at:raise ValidationError('Unsupported workbook name layout.')
            text=text[:at.start()]+block+text[at.start():]
        changes['xl/workbook.xml']=text.encode('utf-8')
        styles=original.read('xl/styles.xml').decode('utf-8')
        match=re.search(r'<(?P<prefix>(?:\w+:)?)cellXfs\b[^>]*>(?P<body>.*?)</(?P=prefix)cellXfs>',styles,re.S)
        if not match:raise ValidationError('Unsupported workbook style layout.')
        xfs=re.findall(r'<(?:\w+:)?xf\b[^>]*?(?:/>|>.*?</(?:\w+:)?xf>)',match['body'],re.S)
        remap={};clones=[]
        for positions in plan['marked_positions'].values():
            for style in positions.values():
                if style in remap:continue
                clone=xfs[style]
                clone=re.sub(r'\bfillId="[0-9]+"','fillId="0"',clone,count=1) if 'fillId=' in clone else clone.replace('<'+match['prefix']+'xf','<'+match['prefix']+'xf fillId="0"',1)
                clone=re.sub(r'\bapplyFill="[^"]*"','applyFill="1"',clone,count=1) if 'applyFill=' in clone else clone.replace('<'+match['prefix']+'xf','<'+match['prefix']+'xf applyFill="1"',1)
                remap[style]=len(xfs)+len(clones);clones.append(clone)
        opening=match[0].split('>',1)[0]+'>'
        opening=re.sub(r'\bcount="[0-9]+"',f'count="{len(xfs)+len(clones)}"',opening) if 'count=' in opening else opening[:-1]+f' count="{len(xfs)+len(clones)}">'
        rebuilt=opening+match['body']+''.join(clones)+f'</{match["prefix"]}cellXfs>'
        changes['xl/styles.xml']=(styles[:match.start()]+rebuilt+styles[match.end():]).encode('utf-8')
        for path,positions in plan['marked_positions'].items():
            source=original.read(path).decode('utf-8')
            def restyle(m):
                tag=m[0];ref=re.search(r'\br="([A-Z]+[0-9]+)"',tag)
                if not ref or ref[1] not in positions:return tag
                replacement=f's="{remap[positions[ref[1]]]}"'
                return re.sub(r'\bs="[0-9]+"',replacement,tag,count=1) if re.search(r'\bs="[0-9]+"',tag) else re.sub(r'(/?>)$',lambda m:' '+replacement+m[1],tag)
            changes[path]=re.sub(r'<(?:\w+:)?c\b[^>]*>',restyle,source).encode('utf-8')
        # Standard Excel Custom XML with datastore properties, not an unreferenced ZIP attachment.
        relation_raw=original.read('xl/_rels/workbook.xml.rels')
        relation_tree=ET.fromstring(relation_raw);existing_relation=None;catalog_part=CATALOG_PART
        for r in relation_tree:
            if not r.get('Type','').endswith('/customXml') or r.get('TargetMode')=='External':continue
            target=r.get('Target','');part=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            if part in original.namelist() and read_xml(original,part).tag=='{'+CATALOG_NS+'}catalog':existing_relation=r;catalog_part=part
        if existing_relation is None:
            if CATALOG_PART in original.namelist():raise ValidationError('Unrecognized existing catalog part; do not overwrite it.')
            rid='rIdQaCatalog';used={r.get('Id') for r in relation_tree}
            while rid in used:rid+='X'
            changes['xl/_rels/workbook.xml.rels']=append_xml(relation_raw,'Relationships',f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXml" Target="../{CATALOG_PART}"/>')
        custom=('<qa:catalog xmlns:qa="'+CATALOG_NS+'">'+escape(json.dumps(catalog,separators=(',',':'),ensure_ascii=False))+'</qa:catalog>').encode('utf-8')
        (changes if catalog_part in original.namelist() else new_parts)[catalog_part]=custom
        props='customXml/qaCatalogProps.xml';relpart='customXml/_rels/qaCatalog.xml.rels'
        if existing_relation is None:
            new_parts[props]=('<ds:datastoreItem ds:itemID="{'+str(uuid.uuid4()).upper()+'}" xmlns:ds="http://schemas.openxmlformats.org/officeDocument/2006/customXml"><ds:schemaRefs/></ds:datastoreItem>').encode()
            new_parts[relpart]=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXmlProps" Target="qaCatalogProps.xml"/></Relationships>'
            ct=original.read('[Content_Types].xml')
            changes['[Content_Types].xml']=append_xml(ct,'Types',f'<Override PartName="/{CATALOG_PART}" ContentType="application/xml"/><Override PartName="/{props}" ContentType="application/vnd.openxmlformats-officedocument.customXmlProperties+xml"/>')
        output=BytesIO()
        with ZipFile(output,'w') as saved:
            saved.comment=original.comment
            for info in original.infolist():saved.writestr(info,changes.get(info.filename,original.read(info.filename)))
            for name,content in new_parts.items():saved.writestr(name,content)
    result=output.getvalue();validate_workbook(result,'prepared.xlsx')
    if embedded_catalog(result)!=catalog:raise ValidationError('Embedded catalog verification failed.')
    _,old_names,_,_=package_data(data);sheets,new_names,new_bindings,_=package_data(result)
    if any(new_names.get(name)!=ref for name,ref in old_names.items()):raise ValidationError('An existing workbook name changed.')
    if any(new_bindings.get(name)!=(ref['sheet'],ref['cell']) for name,ref in plan['new_names'].items()):raise ValidationError('A proposed name did not bind to its selected cell.')
    if any(s['positions'] for s in sheets):raise ValidationError('Some explicit marking fills were not removed.')
    with ZipFile(BytesIO(data)) as before,ZipFile(BytesIO(result)) as after:
        for part in before.namelist():
            if part not in changes and before.read(part)!=after.read(part):raise ValidationError('Unrelated workbook content changed.')
        for part in plan['marked_positions']:
            first=read_xml(before,part);second=read_xml(after,part)
            for tree in (first,second):
                for cell in tree.findall('.//s:sheetData/s:row/s:c',NS):cell.attrib.pop('s',None)
            if ET.tostring(first)!=ET.tostring(second):raise ValidationError('Worksheet content changed beyond marking-cell styles.')
    return result,{'source_sha256':sha256(data).hexdigest(),'output_sha256':sha256(result).hexdigest(),
        'counts':plan['counts'],'changed_parts':list(changes),'added_parts':list(new_parts),'catalog':catalog}
