"""Read explicit purple tracking marks without modifying or recalculating XLSX files.

Creates metadata only: source values, formulas and staff details are never exported.
"""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import posixpath
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


def coordinates(address):
    match = re.fullmatch(r'([A-Z]+)([0-9]+)', address)
    if not match: raise ValueError('Invalid cell address')
    column = 0
    for letter in match[1]: column = column * 26 + ord(letter) - 64
    return column, int(match[2])


def inspect(path, color='FF7030A0'):
    data = Path(path).read_bytes()
    digest = sha256(data).hexdigest()
    result = dict(source=Path(path).name, sha256=digest, selection_color=color,
                  selection_rule='Explicit solid RGB fill only; not conditional formatting or input-cell inference.',
                  status='User-selected targets; semantic units and stable-name bindings still require validation.',
                  sheets=[], fields=[])
    with ZipFile(BytesIO(data)) as archive:
        styles = ET.fromstring(archive.read('xl/styles.xml'))
        fills = list(styles.find('s:fills', NS))
        xfs = list(styles.find('s:cellXfs', NS))
        fill_ids = set()
        for index, fill in enumerate(fills):
            pattern = fill.find('s:patternFill', NS)
            foreground = pattern.find('s:fgColor', NS) if pattern is not None else None
            if pattern is not None and pattern.get('patternType') == 'solid' and foreground is not None and foreground.get('rgb','').upper() == color:
                fill_ids.add(index)
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(t.text or '' for t in x.findall('.//s:t', NS))
                       for x in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        existing_names = {n.get('name','').lower() for n in workbook.findall('s:definedNames/s:definedName',NS)}
        if any(name.startswith('qa_monthly_') for name in existing_names):
            raise ValueError('Workbook already has tracking identities. Resolve existing names; do not regenerate them from colors or coordinates.')
        relationships = {r.get('Id'):r.get('Target') for r in ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        sequence = 0
        for sheet in workbook.findall('s:sheets/s:sheet',NS):
            target = relationships[sheet.get(RID)]
            member = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
            tree = ET.fromstring(archive.read(member))
            merges = []
            for item in tree.findall('s:mergeCells/s:mergeCell',NS):
                reference = item.get('ref'); bounds = reference.split(':')
                merges.append((reference, bounds[0], coordinates(bounds[0]), coordinates(bounds[-1])))
            cells = {c.get('r'):c for c in tree.findall('.//s:sheetData/s:row/s:c',NS)}
            selected = {}
            count = 0
            for address, cell in cells.items():
                style = xfs[int(cell.get('s','0'))]
                if int(style.get('fillId','0')) not in fill_ids: continue
                count += 1; anchor = address; reference = address
                x,y = coordinates(address)
                for merged, first, (x1,y1), (x2,y2) in merges:
                    if x1<=x<=x2 and y1<=y<=y2:
                        anchor=first;reference=merged;break
                selected.setdefault(anchor, dict(range=reference, positions=[]))['positions'].append(address)
            kinds = Counter()
            for anchor, info in selected.items():
                cell = cells.get(anchor)
                value = cell.find('s:v',NS) if cell is not None else None
                raw = value.text if value is not None else None
                kind = cell.get('t','n') if cell is not None else 'blank'
                if kind=='s' and raw is not None: raw=strings[int(raw)]
                if kind=='inlineStr':raw=''.join(t.text or '' for t in cell.findall('.//s:t',NS))
                category = 'blank' if raw is None else 'error' if kind=='e' else 'recorded status' if str(raw).strip().lower() in ('yes','no','pass','fail') else 'text' if kind in ('s','str','inlineStr') else 'numeric or date'
                kinds[category] += 1
                while True:
                    sequence += 1; name=f'QA_Monthly_{sequence:04d}'
                    if name.lower() not in existing_names: break
                result['fields'].append(dict(sheet=sheet.get('name'), cell=anchor, selected_range=info['range'],
                    purple_positions=info['positions'], category=category,
                    formula=cell is not None and cell.find('s:f',NS) is not None,
                    proposed_name=name, binding_status='not written to workbook'))
            result['sheets'].append(dict(sheet=sheet.get('name'), purple_positions=count,
                                         tracking_fields=len(selected), categories=dict(kinds)))
    if sha256(Path(path).read_bytes()).hexdigest()!=digest:
        raise ValueError('Workbook changed during inspection; retry on a stable copy.')
    result['purple_positions']=sum(s['purple_positions'] for s in result['sheets'])
    result['tracking_fields']=len(result['fields'])
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--manifest',type=Path)
    args=parser.parse_args()
    result=inspect(args.source)
    if args.manifest:
        if args.manifest.resolve()==args.source.resolve(): parser.error('Manifest cannot overwrite the source')
        args.manifest.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='fields'},indent=2))
