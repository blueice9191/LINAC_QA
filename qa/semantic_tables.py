"""Content identities for energy QA tables; no numeric result-value matching."""
from collections import defaultdict,Counter
from decimal import Decimal,InvalidOperation
import re
from .marked_workbooks import address
from .workbook_extraction import NS
from .historical_matching import normalize

def number(value):
    try:
        n=Decimal(str(value).strip())
        return format(n.normalize(),'f') if n.is_finite() else None
    except InvalidOperation:return None

def beam(value,hint=None):
    text=str(value).strip()
    m=re.fullmatch(r'(\d+(?:\.\d+)?)\s*(MeV|(?:MV|X)\s*FFF|FFF|MV|X)\s*(?:\(([^)]*)\))?',text,re.I)
    if m:
        kind='electron' if m[2].casefold()=='mev' else 'photon'
        qualifier=re.sub(r'\d+(?:\.\d+)?',lambda m:number(m[0]),(m[3] or '').casefold())
        qualifier=re.sub(r'[^a-z0-9.]','',qualifier)
        return kind,number(m[1]),'fff' in m[2].casefold(),qualifier
    n=number(text)
    return (hint,n,False,'') if hint in ('electron','photon') and n is not None else None

def header(value):
    key=normalize(value)
    if key in {'energy','engergy','energydepth','engergydepth','energymv','energymev'}:return 'id:energy'
    if key.startswith('wedgeangle'):return 'id:wedge'
    if key in {'collimatorangle','collimatorangledeg'}:return 'id:collimator'
    if key in {'pass','passyn','passfail','sat','satyn','result','outcome'} or re.fullmatch(r'(?:pass|sat)\d.*',key):return 'outcome'
    if re.fullmatch(r'[xy](?:flatness|symmetry)%?',key):return key
    if key in {'measstd','measuredstandard','measuredstandardfactor'}:return 'measured/standard'
    if key in {'depthcm','shallowdepthcm','deeperdepthcm','rawr1','rawr2','rawr3','meanrawreading','tpcorrectedmeanreading','monthlyoutput','rawbaseline','correctedbaseline','tg51output','monthlypddratio','baselinepddratio','pddratiodiff%','pddshiftmm','muset','mu1reading','mu2reading','%difference','rdg1','rdg2','avgreading','measuredfactor','standardfactorpinnacle'}:return key
    return None

def role_before(rows,previous,current):
    role='current'
    for r in sorted(rows):
        if not previous<r<current:continue
        literals=[v for _,v,c in rows[r] if c.find('s:f',NS) is None and v.strip() and c.get('t') in {'s','inlineStr','str'}]
        if len(literals)>2:continue
        for value in literals:
            text=value.strip().casefold()
            if re.match(r'^(?:commissioning\s+)?baseline\b',text) or text.startswith('solid water baseline'):role='baseline'
            elif re.match(r'^difference\b',text):role='difference'
            elif text.startswith('monthly qa') or re.match(r'(?:photons|electrons)\s*\(',text):role='current'
    return role

def describe(sheet):
    rows=defaultdict(list)
    for ref,cell in sheet['cells'].items():
        x,y=address(ref);rows[y].append((x,sheet['text'].get(ref,''),cell))
    candidates=[]
    for r,entries in sorted(rows.items()):
        headers={x:header(v) for x,v,c in entries if c.find('s:f',NS) is None and c.get('t') in {'s','inlineStr','str'} and header(v)}
        metrics=[k for k in headers.values() if not k.startswith('id:')]
        if len(metrics)<2:continue
        explicit=[x for x,k in headers.items() if k=='id:energy']
        if len(explicit)>1:continue
        hint=None
        if explicit:
            raw=next(v for x,v,c in entries if x==explicit[0])
            if re.search(r'mev',raw,re.I):hint='electron'
            elif re.search(r'mv',raw,re.I):hint='photon'
        hits=Counter()
        for rr,values in rows.items():
            if r<rr<=r+6:
                for x,v,c in values:
                    if c.find('s:f',NS) is None and beam(v,hint if explicit and x==explicit[0] else None):hits[x]+=1
        energy=explicit[0] if explicit else next(iter(hits)) if len(hits)==1 else None
        if energy is None or not hits.get(energy):continue
        candidates.append({'header':r,'headers':headers,'energy_col':energy,'hint':hint})
    for i,t in enumerate(candidates):
        t['end']=candidates[i+1]['header'] if i+1<len(candidates) else max(rows,default=0)+1
        t['role']=role_before(rows,candidates[i-1]['header'] if i else 0,t['header'])
        t['rows']={}
        for r,values in rows.items():
            if not t['header']<r<t['end']:continue
            by={x:(v,c) for x,v,c in values};value=by.get(t['energy_col'])
            if not value or value[1].find('s:f',NS) is not None:continue
            identity=beam(value[0],t['hint'])
            if identity is None:continue
            parts=[('beam',identity)]
            for x,key in t['headers'].items():
                if key in {'id:wedge','id:collimator'}:
                    if x not in by:parts.append((key,None));continue
                    raw=by[x][0]
                    if key=='id:collimator':raw=re.sub(r'deg(?:rees)?|[°˚]','',raw,flags=re.I).strip()
                    parts.append((key,number(raw) or normalize(raw)))
            t['rows'][r]=tuple(sorted(parts))
        families={dict(key)['beam'][0] for key in t['rows'].values()}
        t['family']=next(iter(families)) if len(families)==1 else None
        banners=[]
        for row,values in rows.items():
            if not (candidates[i-1]['header'] if i else 0)<row<t['header']:continue
            for x,value,cell in values:
                if cell.find('s:f',NS) is not None:continue
                text=value.strip().casefold()
                if t['family'] and (re.search(r'\b'+t['family']+r'\s+energy\s+check\b',text) or re.match(t['family']+r's\s*\(',text)):
                    banners.append((bool(re.search(r'energy\s+check',text)),row,x))
        t['banner']=max(banners) if banners else None
    return candidates

def match_label(cell,template,old,template_tables,old_tables):
    text=template['text'].get(cell,'').casefold()
    family='photon' if re.search(r'\bphoton\s+energy\s+check\b',text) else 'electron' if re.search(r'\belectron\s+energy\s+check\b',text) else None
    if family is None:return False,None,'not an identified energy-check title'
    targets=[t for t in template_tables if t['family']==family and t['role']=='current' and 'monthlypddratio' in t['headers'].values() and t['banner'] and t['banner'][1:]==(address(cell)[1],address(cell)[0])]
    if len(targets)!=1:return True,None,'ambiguous template energy-check table'
    target=targets[0];candidates=[]
    for t in old_tables:
        if t['family']!=family or t['role']!='current' or not t['banner']:continue
        if not method_keys(target)<=set(t['headers'].values()) or not (set(t['rows'].values()) & set(target['rows'].values())):continue
        _,row,col=t['banner']
        ref=next((r for r in old['cells'] if address(r)==(col,row)),None)
        if ref:candidates.append(ref)
    return (True,candidates[0],'content match: equivalent '+family+' PDD-table heading; review source wording') if len(candidates)==1 else (True,None,'energy-check heading is missing or ambiguous')

def method_keys(table):
    return {k for k in table['headers'].values() if k in {'xflatness%','xsymmetry%','yflatness%','ysymmetry%','monthlyoutput','monthlypddratio','pddratiodiff%','pddshiftmm','measured/standard','%difference'}}

def match_cell(cell,template,old,template_tables,old_tables):
    x,y=address(cell)
    target=[t for t in template_tables if t['header']<y<t['end'] and y in t['rows'] and x in t['headers'] and not t['headers'][x].startswith('id:')]
    if len(target)!=1:return False,None,'not an identified energy-table field'
    table=target[0];metric=table['headers'][x];identity=table['rows'][y];candidates=[]
    # A duplicate energy/setup within the template table is itself ambiguous.
    if list(table['rows'].values()).count(identity)!=1:return True,None,'duplicate energy/setup in template table'
    for source in old_tables:
        common={k for k in table['headers'].values() if not k.startswith('id:')} & {k for k in source['headers'].values() if not k.startswith('id:')}
        if source['role']!=table['role'] or len(common)<2 or not method_keys(table)<=set(source['headers'].values()):continue
        columns=[xx for xx,key in source['headers'].items() if key==metric]
        if len(columns)!=1:continue
        for row,key in source['rows'].items():
            if key!=identity:continue
            ref=next((r for r in old['cells'] if address(r)==(columns[0],row)),None)
            if ref:candidates.append(ref)
    if len(candidates)!=1:return True,None,'energy table/row/header is missing or ambiguous'
    return True,candidates[0],f"content match: {table['role']} table, {identity}, column {metric}"
