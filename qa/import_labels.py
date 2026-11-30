"""Copy truly missing template headings into an additive label sheet."""
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from xml.sax.saxutils import escape,quoteattr
import re
from .historical_matching import package_data,normalize,reference
from .marked_workbooks import append_xml
from .workbook_extraction import NS,read_xml
from .workbook_services import validate_workbook
from django.core.exceptions import ValidationError

VERSION='missing-section-labels-v1'

def label_key(value):
    value=re.sub(r'^(?:part\s+)?[a-z](?:\.?\d+(?:\.\d+)*)?[.:)]?\s+','',value.strip(),flags=re.I)
    return normalize(value)

def fill_blank(raw,ref,text):
    value=raw.decode('utf-8')
    pattern=r'<(?P<tag>(?:\w+:)?c)\b(?=[^>]*\br="'+re.escape(ref)+r'")(?P<attrs>[^>]*?)(?:\s*/>|>(?P<body>.*?)</(?P=tag)>)'
    m=re.search(pattern,value,re.S)
    if not m:raise ValidationError('Cannot fill the existing blank section-label cell.')
    attrs=re.sub(r'\s+t="[^"]*"','',m['attrs']);body=m['body'] or '';prefix=m['tag'][:-1]
    body=re.sub(r'<(?:\w+:)?(?:v|is)\b[^>]*/>|<(?:\w+:)?v\b[^>]*>.*?</(?:\w+:)?v>|<(?:\w+:)?is\b[^>]*>.*?</(?:\w+:)?is>','',body,flags=re.S)
    inline=f'<{prefix}is><{prefix}t xml:space="preserve">'+escape(text)+f'</{prefix}t></{prefix}is>'
    ext=re.search(r'<(?:\w+:)?extLst\b',body)
    body=body[:ext.start()]+inline+body[ext.start():] if ext else body+inline
    replacement='<'+m['tag']+attrs+' t="inlineStr">'+body+'</'+m['tag']+'>'
    return (value[:m.start()]+replacement+value[m.end():]).encode('utf-8')

def add_missing_labels(template,data,plan):
    templates,_,_,_=package_data(template);sources,_,_,_=package_data(data)
    tby={s['name']:s for s in templates};sby={s['name']:s for s in sources};insertions=[];new=[];fills=[]
    for field in plan['fields']:
        if not field['name'].endswith('_Label'):continue
        text=tby[field['template_sheet']]['text'].get(field['template_cell'],'')
        if not text.strip():continue
        if field['existing'] and field['binding']:
            from .historical_matching import parse_reference
            sheet,ref=parse_reference(field['binding'],sby);s=sby[sheet];cell=s['cells'][ref]
            if s['text'].get(ref,'').strip() or cell.find('s:f',NS) is not None:continue
            if any(label_key(v)==label_key(text) for v in s['text'].values() if v.strip()):continue
            # Never write into a merged-cell interior.
            from .legacy_labels import inside
            with ZipFile(BytesIO(data)) as z:merged=read_xml(z,s['path']).findall('s:mergeCells/s:mergeCell',NS)
            if any(inside(ref,m.get('ref','')) and m.get('ref','').split(':')[0].replace('$','')!=ref for m in merged):continue
            fills.append({'name':field['name'],'text':text,'template_sheet':field['template_sheet'],'template_cell':field['template_cell'],'source_sheet':sheet,'sheet':sheet,'cell':ref,'reused':False,'existing_blank':True})
            continue
        if field['binding'] or field['existing']:continue
        target=plan['sheet_pairs'].get(field['template_sheet'])
        if target is None:
            matches=[s['name'] for s in sources if normalize(s['name'])==normalize(field['template_sheet'])]
            target=matches[0] if len(matches)==1 else None
        if target is None:continue  # Do not fabricate a missing worksheet/test.
        # Unmatched is not necessarily missing: duplicated or formula-generated
        # existing headings are preserved for manual disambiguation.
        if any(label_key(v)==label_key(text) for v in sby[target]['text'].values() if v.strip()):continue
        reused=None
        for s in sources:
            if s['text'].get('A1')!='Tracking name' or s['text'].get('B1')!='Copied template section label':continue
            for ref,v in s['text'].items():
                if re.fullmatch(r'A[0-9]+',ref) and v==field['name']:
                    r=ref[1:]
                    if s['text'].get('B'+r)==text and s['text'].get('C'+r)==field['template_sheet'] and s['text'].get('D'+r)==field['template_cell']:reused=(s['name'],'B'+r)
        item={'name':field['name'],'text':text,'template_sheet':field['template_sheet'],'template_cell':field['template_cell'],'source_sheet':target}
        if reused:item.update(sheet=reused[0],cell=reused[1],reused=True);insertions.append(item)
        else:new.append(item)
    if not new and not fills:return data,{'version':VERSION,'labels':insertions,'added':0}
    taken={s['name'].casefold() for s in sources};name='QA Section Labels';suffix=2
    while name.casefold() in taken:name='QA Section Labels '+str(suffix);suffix+=1
    with ZipFile(BytesIO(data)) as z:
        parts=set(z.namelist());index=1
        while f'xl/worksheets/qaLabels{index}.xml' in parts:index+=1
        part=f'xl/worksheets/qaLabels{index}.xml'
        rels=read_xml(z,'xl/_rels/workbook.xml.rels');rid='rIdImportedLabels'
        while rid in {r.get('Id') for r in rels}:rid+='X'
        book=read_xml(z,'xl/workbook.xml');sid=max(int(s.get('sheetId')) for s in book.findall('s:sheets/s:sheet',NS))+1
        columns=['Tracking name','Copied template section label','Original template worksheet','Original template cell']
        rows=[]
        def row(r,values):
            return f'<row r="{r}">'+''.join(f'<c r="{chr(65+i)}{r}" t="inlineStr"><is><t xml:space="preserve">'+escape(value)+'</t></is></c>' for i,value in enumerate(values))+'</row>'
        rows.append(row(1,columns))
        for r,item in enumerate(new,2):
            item.update(sheet=name,cell='B'+str(r),reused=False)
            rows.append(row(r,[item['name'],item['text'],item['template_sheet'],item['template_cell']]))
        changes={
            'xl/workbook.xml':append_xml(z.read('xl/workbook.xml'),'sheets',f'<sheet name={quoteattr(name)} sheetId="{sid}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="{rid}"/>'),
            'xl/_rels/workbook.xml.rels':append_xml(z.read('xl/_rels/workbook.xml.rels'),'Relationships',f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/qaLabels{index}.xml"/>'),
            '[Content_Types].xml':append_xml(z.read('[Content_Types].xml'),'Types',f'<Override PartName="/{part}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')}
        if not new:changes={}
        for item in fills:
            path=sby[item['sheet']]['path'];changes[path]=fill_blank(changes.get(path,z.read(path)),item['cell'],item['text'])
        xml=('<worksheet xmlns="'+NS['s']+'"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="1" width="38" customWidth="1"/><col min="2" max="2" width="110" customWidth="1"/><col min="3" max="4" width="30" customWidth="1"/></cols><sheetData>'+''.join(rows)+'</sheetData></worksheet>').encode('utf-8')
        out=BytesIO()
        with ZipFile(out,'w') as saved:
            saved.comment=z.comment
            for info in z.infolist():saved.writestr(info,changes.get(info.filename,z.read(info.filename)))
            if new:
                info=ZipInfo(part,date_time=(1980,1,1,0,0,0));info.compress_type=ZIP_DEFLATED;saved.writestr(info,xml)
    result=out.getvalue();validate_workbook(result,'labeled.xlsx');package_data(result)
    return result,{'version':VERSION,'labels':insertions+new+fills,'added':len(new)+len(fills)}

def apply_label_bindings(plan,report):
    by={v['name']:v for v in report['labels']}
    for field in plan['fields']:
        if field['name'] in by:
            item=by[field['name']]
            field.update(binding=reference(item['sheet'],item['cell']),value=item['text'],reason='Missing section heading copied from selected linac template',formula='')
    plan['matched']=sum(bool(f['binding']) for f in plan['fields'])
