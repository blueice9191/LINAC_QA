"""User-authorized legacy labels only; never recalculate or change thresholds."""
from io import BytesIO
from hashlib import sha256
from zipfile import ZipFile
import re
from xml.sax.saxutils import escape
from django.core.exceptions import ValidationError
from .historical_matching import package_data
from .marked_workbooks import address
from .workbook_extraction import NS
from .workbook_services import validate_workbook

VERSION='legacy-labels-v1'
OUTCOME=re.compile(r'"(yes|no)"',re.I)

def output_formula(formula):
    # Calibration-due/configuration logic is not a QA outcome. Text comparisons
    # against other cells need explicit dependency review, rather than rewriting.
    return (bool(re.search(r'\bIF\s*\(',formula,re.I)) and
        bool(re.search(r'"yes"',formula,re.I)) and bool(re.search(r'"no"',formula,re.I)) and
        not re.search(r'DATEDIF|TODAY\s*\(|(?:=|<|>)\s*"(?:yes|no)"',formula,re.I))

def inside(ref,regions):
    x,y=address(ref)
    for region in regions.split():
        parts=region.replace('$','').split(':')
        if not all(re.fullmatch('[A-Z]+[0-9]+',p) for p in parts):continue
        a,b=address(parts[0]),address(parts[-1])
        if a[0]<=x<=b[0] and a[1]<=y<=b[1]:return True
    return False

def normalize_legacy(data):
    validate_workbook(data,'legacy.xlsx');sheets,_,_,_=package_data(data)
    edits=[];changes={};format_checks=0
    with ZipFile(BytesIO(data)) as archive:
        for sheet in sheets:
            selected={};masters={}
            for ref,cell in sheet['cells'].items():
                f=cell.find('s:f',NS)
                if f is not None and f.get('t')=='shared' and f.text:masters[f.get('si')]=f.text
            odi=any('odi' in v.casefold() or ('optical' in v.casefold() and 'indicator' in v.casefold()) for v in sheet['text'].values())
            header=lambda text:bool(re.fullmatch(r'(?:pass(?:\([^)]*\))?|pass\s*\?|sat\s*\?|result|outcome)',text.strip(),re.I))
            for ref,cell in sheet['cells'].items():
                value=sheet['text'].get(ref,'');f=cell.find('s:f',NS)
                formula=(f.text or '') if f is not None else ''
                effective=formula or (masters.get(f.get('si'),'') if f is not None else '')
                if odi and re.fullmatch(r'\s*(?:Mechanical Test|Optical Distance Location)\s*\(mm\)\s*:?\s*',value,re.I):
                    selected[ref]={'kind':'ODI unit label','value':re.sub(r'\(mm\)','(cm)',value,flags=re.I),'formula':None}
                elif output_formula(effective):
                    selected[ref]={'kind':'Outcome wording','value':{'yes':'Pass','no':'Fail'}.get(value.strip().casefold(),value),'formula':OUTCOME.sub(lambda m:'"'+('Pass' if m[1].lower()=='yes' else 'Fail')+'"',formula)}
                elif f is None and value.strip().casefold() in ('yes','no'):
                    x,y=address(ref)
                    evidence=any(header(v) and ((address(c)[0]==x and 0<y-address(c)[1]<=12) or (address(c)[1]==y and 0<x-address(c)[0]<=8)) for c,v in sheet['text'].items())
                    legend=sheet['name'].casefold()=='key'
                    if evidence or legend:selected[ref]={'kind':'Outcome legend' if legend else 'Outcome wording','value':'Pass' if value.strip().lower()=='yes' else 'Fail','formula':None}
            if not selected:continue
            raw=archive.read(sheet['path']).decode('utf-8')
            for ref,change in selected.items():
                pattern=r'<(?:\w+:)?c\b(?=[^>]*\br="'+re.escape(ref)+r'")[^>]*>.*?</(?:\w+:)?c>'
                match=re.search(pattern,raw,re.S)
                if not match:raise ValidationError('Unsupported legacy cell encoding: '+sheet['name']+'!'+ref)
                original=match[0];head,body=original.split('>',1);closing=re.search(r'</(?:\w+:)?c>$',body)[0];body=body[:-len(closing)]
                prefix=re.match(r'<((?:\w+:)?)c\b',head)[1]
                if change['formula'] is not None:
                    body=re.sub(r'(<(?:\w+:)?f\b[^>]*>).*?(</(?:\w+:)?f>)',lambda m:m[1]+escape(change['formula'])+m[2],body,flags=re.S)
                    if change['value']!=sheet['text'].get(ref,''):
                        body=re.sub(r'<(?:\w+:)?v\b[^>]*>.*?</(?:\w+:)?v>',lambda m:f'<{prefix}v>'+escape(change['value'])+f'</{prefix}v>',body,flags=re.S)
                        head=re.sub(r'\s+t="[^"]*"','',head)+' t="str"'
                else:
                    head=re.sub(r'\s+t="[^"]*"','',head)+' t="inlineStr"'
                    body=re.sub(r'<(?:\w+:)?v\b[^>]*>.*?</(?:\w+:)?v>|<(?:\w+:)?is\b[^>]*>.*?</(?:\w+:)?is>','',body,flags=re.S)
                    inline=f'<{prefix}is><{prefix}t>'+escape(change['value'])+f'</{prefix}t></{prefix}is>'
                    ext=re.search(r'<(?:\w+:)?extLst\b',body)
                    body=body[:ext.start()]+inline+body[ext.start():] if ext else body+inline
                replacement=head+'>'+body+closing
                if replacement==original:continue
                raw=raw[:match.start()]+replacement+raw[match.end():]
                previous_formula=sheet['cells'][ref].find('s:f',NS)
                edits.append({'sheet':sheet['name'],'cell':ref,'kind':change['kind'],'before':sheet['text'].get(ref,''),'after':change['value'],
                    'formula_before':(previous_formula.text or '') if previous_formula is not None else None,'formula_after':change['formula']})
            def formatting(match):
                nonlocal format_checks
                block=match[0];regions=re.search(r'\bsqref="([^"]+)"',block)
                if not regions or not any(inside(c,regions[1]) for c in selected):return block
                # Mixed ranges containing untouched Yes/No flags stay unchanged.
                if any(v.strip().casefold() in ('yes','no') and c not in selected and inside(c,regions[1]) for c,v in sheet['text'].items()):return block
                def replace(m):
                    nonlocal format_checks
                    format_checks+=1
                    return '"'+('Pass' if m[1].lower()=='yes' else 'Fail')+'"'
                return OUTCOME.sub(replace,block)
            raw=re.sub(r'<(?:\w+:)?conditionalFormatting\b.*?</(?:\w+:)?conditionalFormatting>',formatting,raw,flags=re.S)
            changes[sheet['path']]=raw.encode('utf-8')
        if not changes:return data,{'version':VERSION,'cells':[],'format_tokens':0,'source_sha256':sha256(data).hexdigest(),'output_sha256':sha256(data).hexdigest()}
        out=BytesIO()
        with ZipFile(out,'w') as target:
            target.comment=archive.comment
            for info in archive.infolist():target.writestr(info,changes.get(info.filename,archive.read(info.filename)))
    result=out.getvalue();validate_workbook(result,'normalized.xlsx')
    after_sheets,_,_,_=package_data(result);after={s['name']:s for s in after_sheets};changed={(e['sheet'],e['cell']) for e in edits}
    mask=lambda f:re.sub(r'"(?:yes|no|pass|fail)"','"OUTCOME"',f or '',flags=re.I)
    for sheet in sheets:
        for ref,cell in sheet['cells'].items():
            if (sheet['name'],ref) not in changed and sheet['text'][ref]!=after[sheet['name']]['text'].get(ref):raise ValidationError('Unexpected legacy value change.')
            f=cell.find('s:f',NS);nf=after[sheet['name']]['cells'][ref].find('s:f',NS)
            if f is not None and (nf is None or mask(f.text)!=mask(nf.text)):raise ValidationError('Numeric formula logic changed during normalization.')
            if f is not None and sheet['text'][ref]==after[sheet['name']]['text'].get(ref) and cell.get('t')!=after[sheet['name']]['cells'][ref].get('t'):raise ValidationError('A formula cache type changed during normalization.')
    return result,{'version':VERSION,'cells':edits,'format_tokens':format_checks,'source_sha256':sha256(data).hexdigest(),'output_sha256':sha256(result).hexdigest()}
