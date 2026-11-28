"""Conservative, reviewable name transfer; source measurements are never rewritten."""
from collections import Counter,defaultdict
from copy import deepcopy
from datetime import datetime,timedelta
from io import BytesIO
from hashlib import sha256
import json,posixpath,re,uuid
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape,quoteattr
from zipfile import ZipFile
from django.core.exceptions import ValidationError
from .marked_workbooks import package_data as _package_data,address,append_xml,embedded_catalog,CATALOG_NS,CATALOG_PART
from .workbook_extraction import NS,REFERENCE,read_xml,catalog_for_workbook,catalog_fields
from .workbook_services import validate_workbook

NAME=re.compile(r'QA_Monthly_[A-Za-z0-9_]+_(?:Label|[0-9]{4,})$')
GENERIC={'date','physicist','machine','linac','serial','comments','comment','notes','pass','fail','yes','no','na'}

def package_data(data):
    try:return _package_data(data)
    except (KeyError,TypeError,ValueError,IndexError,AttributeError,ET.ParseError) as exc:
        raise ValidationError('This workbook has unsupported or incomplete worksheet/style metadata. Save a valid .xlsx copy in Excel and try again.') from exc

def normalize(value):
    text=re.sub(r'\s+',' ',str(value)).strip()
    text=re.sub(r'^(?:section\s+)?[A-Z](?:\d+(?:\.\d+)*)?[.:)]\s*','',text,flags=re.I)
    # Canonicalize photon beam notation, including labels inside table headings.
    # An explicit X/MV marker or FFF is required: plain numbers and electrons
    # must not become photon energies. Preserve the FFF distinction.
    text=re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)\s*(?:(?:mv|x)\s*(fff)?|(fff))(?![\w])',
        lambda m:str(float(m[1])).removesuffix('.0')+'x'+('fff' if m[2] or m[3] else ''),text,flags=re.I)
    return re.sub(r'[^a-z0-9%]+','',text.casefold())

def anchors(sheet,low=0,high=1048577):
    result=defaultdict(list)
    for ref,cell in sheet['cells'].items():
        if cell.get('t') not in {'s','inlineStr','str'} or cell.find('s:f',NS) is not None:continue
        x,y=address(ref);key=normalize(sheet['text'].get(ref,''))
        if low<=y<high and len(key)>=2 and any(c.isalpha() for c in key) and key not in {'pass','fail','yes','no','na'}:result[key].append((ref,x,y))
    return result

def pair_sheets(template,old):
    pairs={};claimed=set()
    for sheet in template:
        keys=set(anchors(sheet))-GENERIC;scores=[]
        for candidate in old:
            if candidate['name'] in claimed:continue
            other=set(anchors(candidate))-GENERIC;common=len(keys&other)
            score=2*common/max(1,len(keys)+len(other))
            exact=normalize(sheet['name'])==normalize(candidate['name'])
            if exact and common>=1:scores.append((2+score,candidate,'same worksheet name; labels overlap'))
            elif common>=4 and score>=.45:scores.append((score,candidate,f'renamed worksheet; {common} shared labels'))
        scores.sort(key=lambda v:v[0],reverse=True)
        if scores and (len(scores)==1 or scores[0][0]-scores[1][0]>=.15):
            _,candidate,why=scores[0];pairs[sheet['name']]=(candidate,why);claimed.add(candidate['name'])
    return pairs

def reference(sheet,cell):
    col,row=re.fullmatch(r'([A-Z]+)([0-9]+)',cell).groups()
    return "'"+sheet.replace("'","''")+"'!$"+col+'$'+row

def parse_reference(value,sheets):
    match=REFERENCE.fullmatch(value.strip())
    if not match:raise ValidationError('Use a single cell reference such as \'Output\'!D5, or leave it blank to skip.')
    sheet=(match[1] or match[2]).replace("''", "'");cell=match[3].upper()+match[4]
    if sheet not in sheets or cell not in sheets[sheet]['cells']:raise ValidationError('The selected cell does not exist in this uploaded workbook.')
    return sheet,cell

def section_bounds(name,cell,sheet,bindings,old):
    y=address(cell)[1];labels=sorted((address(c)[1],normalize(sheet['text'].get(c,''))) for n,(s,c) in bindings.items() if n.endswith('_Label') and s==sheet['name'])
    before=[v for v in labels if v[0]<=y]
    if not before:return (0,1048577,0,1048577)
    low,key=before[-1];high=next((r for r,_ in labels if r>low),1048577)
    index=anchors(old)
    if len(index.get(key,[]))!=1:return (0,1048577,0,1048577)
    oldlow=index[key][0][2]
    following=[index[k][0][2] for r,k in labels if r>low and len(index.get(k,[]))==1 and index[k][0][2]>oldlow]
    return low,high,oldlow,min(following,default=1048577)

CELL_TOKEN=re.compile(r'(?<![\w.])(\$?)([A-Z]{1,3})(\$?)([0-9]+)(?![\w.(])',re.I)

def formula_at(sheet,ref):
    """Resolve shared-formula references structurally; never evaluate a formula."""
    cell=sheet['cells'][ref];formula=cell.find('s:f',NS)
    if formula is None:return ''
    if formula.text:return formula.text
    if formula.get('t')!='shared':return ''
    masters=[(r,c.find('s:f',NS)) for r,c in sheet['cells'].items() if c.find('s:f',NS) is not None]
    masters=[(r,f) for r,f in masters if f.get('t')=='shared' and f.get('si')==formula.get('si') and f.text]
    if len(masters)!=1:return ''
    master,f=masters[0];mx,my=address(master);x,y=address(ref)
    def translate(m):
        cx,cy=address(m[2].upper()+m[4]);cx+=0 if m[1] else x-mx;cy+=0 if m[3] else y-my
        if not 1<=cx<=16384 or not 1<=cy<=1048576:return '#REF!'
        letters='';n=cx
        while n:n,r=divmod(n-1,26);letters=chr(65+r)+letters
        return m[1]+letters+m[3]+str(cy)
    return ''.join(part if i%2 else CELL_TOKEN.sub(translate,part) for i,part in enumerate(re.split(r'("(?:[^"]|"")*")',f.text)))

def local_dependencies(formula):
    text=re.sub(r'"(?:[^"]|"")*"','',formula)
    if re.search(r'[!\[\]#]',text):return set()
    return {m[2].upper()+m[4] for m in CELL_TOKEN.finditer(text)}

def linked_outcome(field,template,old,template_bindings,fields):
    low,high,oldlow,oldhigh=section_bounds(field['name'],field['template_cell'],template,template_bindings,old)
    if low==0:return None,'outcome section could not be established'
    dependencies=local_dependencies(formula_at(template,field['template_cell']))
    linked=[]
    for f in fields:
        if f['role']=='numeric measurement' and f['template_sheet']==template['name'] and f['template_cell'] in dependencies and f['binding']:
            match=REFERENCE.fullmatch(f['binding']);bound_sheet=(match[1] or match[2]).replace("''","'") if match else None
            if bound_sheet!=old['name']:continue
            if match[3].upper()+match[4] not in old['cells']:continue
            s,c=parse_reference(f['binding'],{old['name']:old})
            if s==old['name'] and low<=address(f['template_cell'])[1]<high and oldlow<=address(c)[1]<oldhigh:linked.append((f['template_cell'],c))
    if not linked:return None,'no already-matched measurement dependency'
    tx,ty=address(field['template_cell']);candidates=[]
    for ref in old['cells']:
        x,y=address(ref)
        if not oldlow<=y<oldhigh:continue
        formula=formula_at(old,ref);strings={s.casefold() for s in re.findall(r'"([^"]*)"',formula)}
        if not ({'pass','fail'}<=strings or {'yes','no'}<=strings):continue
        refs=local_dependencies(formula)
        if len(refs)!=len(dependencies) or not all(c in refs for _,c in linked):continue
        aligned=True
        for t,c in linked:
            ax,ay=address(t);ox,oy=address(c);dx,dy=tx-ax,ty-ay
            if abs(dx)>2 or not 0<=dy<=6 or x-ox!=dx or not 0<=y-oy<=6 or (dy==0)!=(y==oy):aligned=False;break
        if aligned:candidates.append(ref)
    return (candidates[0],'unique outcome formula linked to matched measurement in the same section') if len(candidates)==1 else (None,'outcome dependency missing or ambiguous within the section')

def propose_binding(name,cell,sheet,old,bindings):
    x,y=address(cell);low,high,oldlow,oldhigh=section_bounds(name,cell,sheet,bindings,old)
    ta,oa=anchors(sheet,low,high),anchors(old,oldlow,oldhigh)
    if name.endswith('_Label'):
        key=normalize(sheet['text'].get(cell,''));matches=anchors(old).get(key,[])
        return (matches[0][0],'matching section heading') if len(matches)==1 else (None,'missing or ambiguous section heading')
    matches=[(v[0],oa[k][0]) for k,v in ta.items() if len(v)==1 and len(oa.get(k,[]))==1]
    # Metadata labels such as Date may occur again in a footer. Resolve only
    # when three nearby unique labels agree on an offset and the expected
    # old label is actually present there; never use the old coordinates alone.
    if '_META_' in name:
        offsets=Counter((o[1]-t[1],o[2]-t[2]) for t,o in matches if abs(t[2]-y)<=8)
        ranked=offsets.most_common()
        if ranked and ranked[0][1]>=3 and (len(ranked)==1 or ranked[0][1]>ranked[1][1]):
            dx,dy=ranked[0][0]
            for key,locations in ta.items():
                for loc in locations:
                    if loc[2]==y and 0<x-loc[1]<=3:
                        old_labels=[o for o in oa.get(key,[]) if (o[1],o[2])==(loc[1]+dx,y+dy)]
                        if len(old_labels)==1:
                            target=next((r for r in old['cells'] if address(r)==(x+dx,y+dy)),None)
                            if target:return target,'matching metadata label and three nearby structural anchors'
    row={o[2] for t,o in matches if t[2]==y and abs(t[1]-x)<=12}
    column=[(abs(t[2]-y),o[1]) for t,o in matches if t[1]==x and 0<y-t[2]<=20]
    candidate=None;reason='no unambiguous row/header evidence'
    if len(row)==1:
        oldrow=next(iter(row));column.sort()
        if column:
            oldcol=column[0][1];reason='matching row label and column header'
        else:
            near=[(o[1]-t[1],t) for t,o in matches if abs(t[1]-x)+abs(t[2]-y)<=16]
            votes=Counter(dx for dx,_ in near);rank=votes.most_common()
            if not rank or rank[0][1]<2 or (len(rank)>1 and rank[0][1]==rank[1][1]):return None,reason
            dx=rank[0][0]
            if not any(t[2]==y for delta,t in near if delta==dx):return None,reason
            oldcol=x+dx;reason='matching row label with consistent nearby column offsets'
        if 1<=oldcol<=16384 and oldlow<=oldrow<oldhigh:
            letters='';n=oldcol
            while n:n,r=divmod(n-1,26);letters=chr(65+r)+letters
            candidate=letters+str(oldrow)
    if candidate not in old['cells']:return None,'missing cell or ambiguous layout; skipped'
    return candidate,reason

def output_date_name(catalog,bindings):
    groups=[g for g in catalog['groups'] if 'output' in g.get('display_label','').casefold() and 'dose rate' not in g.get('display_label','').casefold()]
    exact=[g for g in groups if g['group_id']=='monthly.E.output']
    if exact:groups=exact
    names={g.get('report_context',{}).get('measurement_date',{}).get('excel_name') for g in groups};names.discard(None)
    if len(names)==1:return names.pop()
    dates=[f['excel_name'] for f in catalog_fields(catalog) if f.get('metric_id')=='measurement_date' and f['excel_name'] in bindings and 'output' in bindings[f['excel_name']][0].casefold()]
    return dates[0] if len(dates)==1 else None

def read_date(data,sheet,cell):
    sheets,_,_,_=package_data(data);s=next(s for s in sheets if s['name']==sheet);c=s['cells'][cell];text=s['text'][cell].strip()
    if c.get('t')=='e' or not text:return None
    for fmt in ['%Y-%m-%d','%m/%d/%Y','%m/%d/%y','%d-%b-%Y','%Y-%m-%dT%H:%M:%S']:
        try:return datetime.strptime(text,fmt).date().isoformat()
        except ValueError:pass
    if c.get('t') not in ('s','inlineStr','str','d'):
        try:
            with ZipFile(BytesIO(data)) as z:
                styles=read_xml(z,'xl/styles.xml');xf=list(styles.find('s:cellXfs',NS))[int(c.get('s','0'))];num=int(xf.get('numFmtId','0'))
                formats={int(n.get('numFmtId')):n.get('formatCode','') for n in styles.findall('s:numFmts/s:numFmt',NS)}
                code=re.sub(r'"[^"]*"|\\.','',formats.get(num,'')).casefold()
                if not (14<=num<=22 or ('y' in code and ('d' in code or 'm' in code))):return None
                prop=read_xml(z,'xl/workbook.xml').find('s:workbookPr',NS);epoch=datetime(1904,1,1) if prop is not None and prop.get('date1904') in ('1','true') else datetime(1899,12,30)
                result=(epoch+timedelta(days=float(text))).date()
                return result.isoformat() if 1900<=result.year<=9999 else None
        except (ValueError,OverflowError,IndexError,TypeError,KeyError):return None
    return None

def plan_import(template,data):
    from .semantic_tables import describe,match_cell,match_label
    validate_workbook(data,'old.xlsx');validate_workbook(template,'template.xlsx')
    ts,tn,tb,_=package_data(template);old,on,ob,_=package_data(data)
    catalog=catalog_for_workbook(template);pairs=pair_sheets(ts,old);oldby={s['name']:s for s in old};templateby={s['name']:s for s in ts}
    names=[n for n in tn if NAME.fullmatch(n) and n in tb]
    if not names:raise ValidationError('Prepare tracking names in the active monthly linac template first.')
    if len(names)>5000:raise ValidationError('Too many tracking names in this template.')
    fields=[];existing={n.casefold():n for n in on};metadata={f['excel_name']:f for f in catalog_fields(catalog)}
    tables={s:(describe(templateby[s]),describe(pair[0])) for s,pair in pairs.items()}
    for name in names:
        sheet,cell=tb[name];binding=None;why='worksheet could not be matched confidently';content_scoped=False
        if name.casefold() in existing:
            n=existing[name.casefold()];b=ob.get(n)
            if b and b[0] in oldby and b[1] in oldby[b[0]]['cells']:binding=b;why='existing stable tracking name'
            else:why='existing name is broken; preserve it and skip'
        elif sheet in pairs:
            target,pairwhy=pairs[sheet]
            content_scoped,ref,why=match_cell(cell,templateby[sheet],target,*tables[sheet])
            if not content_scoped and name.endswith('_Label'):content_scoped,ref,why=match_label(cell,templateby[sheet],target,*tables[sheet])
            if not content_scoped:ref,why=propose_binding(name,cell,templateby[sheet],target,tb)
            if ref:binding=(target['name'],ref);why=pairwhy+'; '+why
        info=metadata.get(name,{})
        formula=oldby[binding[0]]['cells'][binding[1]].find('s:f',NS) if binding else None
        fields.append({'name':name,'template_sheet':sheet,'template_cell':cell,'binding':reference(*binding) if binding else '', 'reason':why,'value':oldby[binding[0]]['text'].get(binding[1],'')[:200] if binding else '', 'existing':name.casefold() in existing,
            'label':info.get('label') or templateby[sheet]['text'].get(cell,'')[:180], 'role':info.get('role','section label'), 'unit':info.get('unit'), 'dimensions':info.get('dimensions',{}), 'formula':(formula.text or '')[:500] if formula is not None else '', 'content_scoped':content_scoped})
    initially_used={f['binding'] for f in fields if f['binding']}
    for field in fields:
        if field['binding'] or field['existing'] or field.get('content_scoped') or field['role']!='recorded outcome' or field['template_sheet'] not in pairs:continue
        target=pairs[field['template_sheet']][0]
        ref,reason=linked_outcome(field,templateby[field['template_sheet']],target,tb,fields)
        if ref and reference(target['name'],ref) not in initially_used:
            field.update(binding=reference(target['name'],ref),reason=reason,value=target['text'].get(ref,'')[:200],formula=formula_at(target,ref)[:500])
        elif not ref:field['reason']=reason
    used=Counter(f['binding'] for f in fields if f['binding'])
    for f in fields:
        if f['binding'] and used[f['binding']]>1 and not f['existing']:f.update(binding='',reason='several fields propose the same cell; manual review required',value='')
    date_name=output_date_name(catalog,tb);date_field=next((f for f in fields if f['name']==date_name and f['binding']),None)
    date_value=read_date(data,*parse_reference(date_field['binding'],oldby)) if date_field else None
    return {'fields':fields,'catalog':catalog,'date_name':date_name,'date':date_value,'source_sha256':sha256(data).hexdigest(),'template_sha256':sha256(template).hexdigest(),'sheet_pairs':{k:v[0]['name'] for k,v in pairs.items()},'matched':sum(bool(f['binding']) for f in fields),'total':len(fields)}

def prepare_import(data,plan,reviewed):
    if sha256(data).hexdigest()!=plan['source_sha256']:raise ValidationError('Original uploaded bytes changed.')
    sheets,names,bindings,_=package_data(data);by={s['name']:s for s in sheets};additions={};used={}
    for field in plan['fields']:
        value=reviewed.get(field['name'],'').strip()
        if not value:continue
        binding=parse_reference(value,by);same=next((n for n in names if n.casefold()==field['name'].casefold()),None)
        if same:
            if bindings.get(same)!=binding:raise ValidationError('An existing tracking name cannot be reassigned: '+field['name'])
        else:additions[field['name']]=binding
        if binding in used and used[binding]!=field['name']:raise ValidationError('Two reviewed fields point to the same cell: '+field['name'])
        used[binding]=field['name']
    if not used:raise ValidationError('Choose at least one tracked cell to import.')
    catalog=deepcopy(plan['catalog']);catalog.setdefault('source_diagnostics',[]).append('Historical import: names/metadata reviewed against active linac template; saved values and methods require historical review. No recalculation performed.')
    changes={};new={}
    with ZipFile(BytesIO(data)) as z:
        raw=z.read('xl/workbook.xml');text=raw.decode('utf-8');prefix=re.search(r'<((?:\w+:)?)workbook\b',text)[1]
        payload=''.join(f'<{prefix}definedName name={quoteattr(n)}>'+escape(reference(*b))+f'</{prefix}definedName>' for n,b in additions.items())
        if payload:
            if re.search(r'<(?:\w+:)?definedNames\b',text):changes['xl/workbook.xml']=append_xml(raw,'definedNames',payload)
            else:
                block=f'<{prefix}definedNames>{payload}</{prefix}definedNames>'
                insertion=re.search(r'<(?:\w+:)?(?:calcPr|oleSize|customWorkbookViews|pivotCaches|smartTagPr|smartTagTypes|webPublishing|fileRecoveryPr|webPublishObjects|extLst)\b',text)
                if insertion:changes['xl/workbook.xml']=(text[:insertion.start()]+block+text[insertion.start():]).encode()
                else:changes['xl/workbook.xml']=append_xml(raw,'workbook',block)
        relation_raw=z.read('xl/_rels/workbook.xml.rels');rels=ET.fromstring(relation_raw);existing=None;part=CATALOG_PART
        for rel in rels:
            if rel.get('Type','').endswith('/customXml') and rel.get('TargetMode')!='External':
                target=rel.get('Target','');p=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
                if p in z.namelist() and read_xml(z,p).tag=='{'+CATALOG_NS+'}catalog':existing=rel;part=p
        if existing is None:
            if CATALOG_PART in z.namelist():raise ValidationError('Unrecognized catalog content; do not overwrite it.')
            rid='rIdHistoricalCatalog';taken={r.get('Id') for r in rels}
            while rid in taken:rid+='X'
            changes['xl/_rels/workbook.xml.rels']=append_xml(relation_raw,'Relationships',f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXml" Target="../{CATALOG_PART}"/>')
            props='customXml/qaCatalogProps.xml';rp='customXml/_rels/qaCatalog.xml.rels'
            if props in z.namelist() or rp in z.namelist():raise ValidationError('Conflicting existing catalog metadata.')
            new[props]=('<ds:datastoreItem ds:itemID="{'+str(uuid.uuid4()).upper()+'}" xmlns:ds="http://schemas.openxmlformats.org/officeDocument/2006/customXml"><ds:schemaRefs/></ds:datastoreItem>').encode()
            new[rp]=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXmlProps" Target="qaCatalogProps.xml"/></Relationships>'
            changes['[Content_Types].xml']=append_xml(z.read('[Content_Types].xml'),'Types',f'<Override PartName="/{CATALOG_PART}" ContentType="application/xml"/><Override PartName="/{props}" ContentType="application/vnd.openxmlformats-officedocument.customXmlProperties+xml"/>')
        custom=('<qa:catalog xmlns:qa="'+CATALOG_NS+'">'+escape(json.dumps(catalog,separators=(',',':'),ensure_ascii=False))+'</qa:catalog>').encode('utf-8')
        (changes if part in z.namelist() else new)[part]=custom
        out=BytesIO()
        with ZipFile(out,'w') as target:
            target.comment=z.comment
            for info in z.infolist():target.writestr(info,changes.get(info.filename,z.read(info.filename)))
            for name,value in new.items():target.writestr(name,value)
    result=out.getvalue();validate_workbook(result,'imported.xlsx');_,newnames,newbindings,_=package_data(result)
    if any(newnames.get(n)!=v for n,v in names.items()):raise ValidationError('An original workbook name changed.')
    if any(newbindings.get(n)!=b for n,b in additions.items()):raise ValidationError('Reviewed cell name binding failed.')
    if embedded_catalog(result)!=catalog:raise ValidationError('Imported catalog verification failed.')
    with ZipFile(BytesIO(data)) as before,ZipFile(BytesIO(result)) as after:
        if any(before.read(p)!=after.read(p) for p in before.namelist() if p not in changes):raise ValidationError('An unrelated workbook part changed.')
    return result,{'approved_bindings':{n:reference(*b) for b,n in used.items()},'names_added':len(additions),'output_sha256':sha256(result).hexdigest(),'unchanged_original_parts':len([p for p in before.namelist() if p not in changes]),'reader':'historical-reviewed-v1'}
