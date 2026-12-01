"""Read named saved XLSX values. Never evaluate formulas or rewrite the workbook."""
from collections import Counter
from datetime import datetime,timedelta
from decimal import Decimal,InvalidOperation,ROUND_HALF_UP,localcontext
from io import BytesIO
import json
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from django.conf import settings
from django.core.exceptions import ValidationError
from .workbook_services import validate_workbook

NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RID='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
REFERENCE=re.compile(r"^=?(?:(?:'((?:[^']|'')+)')|([^'!]+))!\$?([A-Za-z]{1,3})\$?([1-9][0-9]*)$")


def current_catalog():
    return json.loads((settings.BASE_DIR/'docs/MONTHLY_TEST_CATALOG_DRAFT.json').read_text(encoding='utf-8'))


def catalog_for_workbook(data):
    from copy import deepcopy
    from .marked_workbooks import embedded_catalog,package_data,heading
    catalog=embedded_catalog(data)
    if catalog is None:return current_catalog()
    catalog=deepcopy(catalog);sheets,_,bindings,_=package_data(data)
    by_sheet={s['name']:s for s in sheets};warnings=[]
    for group in catalog['groups']:
        name=group.get('label_name');binding=bindings.get(name)
        if not binding or binding[0] not in by_sheet:
            warnings.append(f'Section label {name} is missing/broken; the last registered label is shown.');continue
        text=by_sheet[binding[0]]['text'].get(binding[1],'')
        if not text:
            warnings.append(f'Section label {name} is blank; the last registered label is shown.');continue
        code,title=heading(text,group['naming_section'])
        if group.get('source_heading') and heading(group['source_heading'],group['naming_section'])==heading(text,group['naming_section']):
            title=group.get('short_label',title)
        group['display_label']=code+' · '+title
    catalog['source_diagnostics']=warnings
    return catalog


def catalog_fields(catalog):
    fields=list(catalog['shared_worksheet_context'])
    for group in catalog['groups']:fields+=group['members']
    names=[f['excel_name'] for f in fields]
    if len(names)!=len(set(names)):raise ValidationError('Catalog contains duplicate field names.')
    return fields


def read_xml(archive,path):
    data=archive.read(path)
    if b'<!DOCTYPE' in data or b'<!ENTITY' in data:raise ValidationError('Unsupported workbook XML declarations.')
    try:return ET.fromstring(data)
    except ET.ParseError as exc:raise ValidationError('Workbook XML cannot be parsed.') from exc


def number_display(number,code):
    code=re.sub(r'"[^"]*"|\\.','',code.split(';')[0])
    match=re.fullmatch(r'([#,0]+)(?:\.([0#]+))?(%)?',code)
    if not match:return format(float(number),'.8g')+(' (raw)' if '%' in code else '')
    places=len(match.group(2) or '')
    if places>12:return format(float(number),'.8g')
    with localcontext() as context:
        context.prec=340
        scaled=number*100 if match.group(3) else number
        rounded=scaled.quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
        return format(rounded,(',' if ',' in match.group(1) else '')+f'.{places}f')+('%' if match.group(3) else '')


def extract_saved(data,catalog):
    validate_workbook(data,'workbook.xlsx')
    definitions=catalog_fields(catalog)
    try:
        with ZipFile(BytesIO(data)) as archive:
            workbook=read_xml(archive,'xl/workbook.xml')
            relationships={r.get('Id'):r.get('Target') for r in read_xml(archive,'xl/_rels/workbook.xml.rels')}
            sheets={}
            for sheet in workbook.findall('s:sheets/s:sheet',NS):
                target=relationships[sheet.get(RID)]
                import posixpath
                path=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
                sheets[sheet.get('name')]=path
            names=workbook.findall('s:definedNames/s:definedName',NS)
            by_name={}
            for name in names:by_name.setdefault(name.get('name','').casefold(),[]).append(name)
            shared=[]
            if 'xl/sharedStrings.xml' in archive.namelist():
                shared=[''.join(t.text or '' for t in list(si.findall('s:t',NS))+list(si.findall('s:r/s:t',NS))) for si in read_xml(archive,'xl/sharedStrings.xml').findall('s:si',NS)]
            formats={};style_formats=[]
            if 'xl/styles.xml' in archive.namelist():
                styles=read_xml(archive,'xl/styles.xml')
                formats={int(n.get('numFmtId')):n.get('formatCode') for n in styles.findall('s:numFmts/s:numFmt',NS)}
                style_formats=[formats.get(int(x.get('numFmtId','0')),{9:'0%',10:'0.00%'}.get(int(x.get('numFmtId','0')),'')) for x in styles.findall('s:cellXfs/s:xf',NS)]
            date1904=workbook.find('s:workbookPr',NS)
            date1904=date1904 is not None and date1904.get('date1904') in ('1','true')
            cells={};output={};warnings=[]
            if any(p.startswith('xl/externalLinks/') for p in archive.namelist()):
                warnings.append('External workbook links exist. Saved results may depend on unavailable or outdated sources; no links were refreshed.')
            warnings.append('Saved results only: Excel recalculation freshness is not independently verified.')
            warnings.append('Catalog units/methods are used. Changes to workbook labels, formulas or meaning need review; valid names alone do not prove semantic compatibility.')
            warnings+=catalog.get('source_diagnostics',[])
            for field in definitions:
                name=field['excel_name'];nodes=by_name.get(name.casefold(),[])
                item={'state':'missing_name','value':None,'raw':None,'display':'—','source':None,'formula':False,'format':''}
                output[name]=item
                if not nodes:continue
                if len(nodes)!=1 or nodes[0].get('localSheetId') is not None:
                    item['state']='conflicting_name';continue
                ref=REFERENCE.fullmatch((nodes[0].text or '').strip())
                if not ref:item['state']='invalid_reference';continue
                sheet=(ref.group(1) or ref.group(2)).replace("''", "'");address=ref.group(3).upper()+ref.group(4)
                column=0
                for letter in ref.group(3).upper():column=column*26+ord(letter)-64
                if sheet not in sheets or column>16384 or int(ref.group(4))>1048576:
                    item['state']='invalid_reference';continue
                if sheet not in cells:
                    cells[sheet]={c.get('r'):c for c in read_xml(archive,sheets[sheet]).findall('.//s:sheetData/s:row/s:c',NS)}
                cell=cells[sheet].get(address);item['source']={'sheet':sheet,'cell':address}
                if cell is None:item['state']='blank';continue
                item['formula']=cell.find('s:f',NS) is not None
                style=int(cell.get('s','0'));item['format']=style_formats[style] if style<len(style_formats) else ''
                kind=cell.get('t','n');value=cell.find('s:v',NS);raw=value.text if value is not None else None
                if kind=='inlineStr':raw=''.join(cell.find('s:is',NS).itertext()) if cell.find('s:is',NS) is not None else ''
                elif kind=='s':
                    try:raw=shared[int(raw)]
                    except (ValueError,TypeError,IndexError):item['state']='invalid_value';continue
                item['raw']=raw
                if kind=='e':item.update(state='excel_error',display=raw or 'Excel error');continue
                if raw is None or raw=='':item['state']='missing_cache' if item['formula'] else 'blank';continue
                if kind in ('s','str','inlineStr','d','b'):
                    item.update(state='ok',value=raw,display=('TRUE' if raw=='1' else 'FALSE') if kind=='b' else raw)
                    if field['role']=='numeric measurement':item.update(state='type_mismatch',value=None)
                    continue
                try:
                    number=Decimal(raw)
                    if not number.is_finite():raise InvalidOperation()
                    numeric=float(number)
                    import math
                    if not math.isfinite(numeric):raise InvalidOperation()
                except (InvalidOperation,ValueError,OverflowError):item['state']='invalid_value';continue
                if field.get('metric_id')=='measurement_date':
                    try:
                        if not date1904 and number==60:raise ValueError('Excel fictitious leap day')
                        epoch=datetime(1904,1,1) if date1904 else datetime(1899,12,30) if number>=60 else datetime(1899,12,31)
                        value=(epoch+timedelta(days=numeric)).isoformat()
                        if value.endswith('T00:00:00'):value=value[:10]
                        item.update(state='ok',value=value,display=value)
                    except (ValueError,OverflowError):item['state']='invalid_value'
                elif field['role']=='recorded outcome':item.update(state='type_mismatch',display=raw)
                else:
                    item.update(state='ok',value=numeric,display=number_display(number,item['format']))
            known={f['excel_name'].casefold() for f in definitions}|{g['label_name'].casefold() for g in catalog['groups'] if g.get('label_name')}
            known|={name.casefold() for name in catalog.get('unselected_section_labels',[]) if isinstance(name,str) and name.endswith('_Label')}
            known|={entry.get('field',{}).get('excel_name','').casefold() for entry in catalog.get('retired_tracking',[]) if isinstance(entry,dict)}
            unknown=sorted({n.get('name') for n in names if n.get('name','').casefold().startswith('qa_monthly_') and n.get('name','').casefold() not in known})
            if unknown:warnings.append('Unregistered tracking names require catalog metadata before trending.')
            return {'fields':output,'counts':dict(Counter(x['state'] for x in output.values())),
                'warnings':warnings,'unknown_names':unknown,'reader_version':'named-saved-v1'}
    except (ET.ParseError,KeyError,ValueError,IndexError,TypeError) as exc:
        raise ValidationError('Workbook saved values or name references cannot be read safely.') from exc
