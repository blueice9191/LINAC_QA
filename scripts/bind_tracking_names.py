"""Add workbook-scoped names only, preserving every other XLSX package part.

Native-feature fallback: general spreadsheet export did not preserve this source.
The caller supplies the reviewed selection manifest; source is never overwritten.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr
from zipfile import ZipFile


def bind(source, manifest, destination):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Do not overwrite the source')
    if destination.exists(): raise ValueError('Destination already exists; choose a new output')
    if sha256(source.read_bytes()).hexdigest() != manifest['sha256']:
        raise ValueError('Source differs from the scanned workbook')
    fields = manifest['fields']; names = [f['proposed_name'] for f in fields]
    if len(set(n.lower() for n in names)) != len(names): raise ValueError('Duplicate names')
    ns = {'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with ZipFile(source) as original:
        raw = original.read('xl/workbook.xml')
        tree = ET.fromstring(raw)
        existing = {n.get('name','').lower() for n in tree.findall('s:definedNames/s:definedName',ns)}
        if existing.intersection(n.lower() for n in names): raise ValueError('Existing name collision')
        additions = []
        for field in fields:
            if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', field['proposed_name']):
                raise ValueError('Invalid name')
            match = re.fullmatch(r'([A-Z]+)([0-9]+)', field['cell'])
            if not match: raise ValueError('Invalid cell reference')
            reference = "'" + field['sheet'].replace("'","''") + "'!$" + match[1] + '$' + match[2]
            additions.append('<definedName name='+quoteattr(field['proposed_name'])+'>'+escape(reference)+'</definedName>')
        xml = raw.decode('utf-8')
        payload = ''.join(additions)
        # Preserve original XML namespace declarations and all existing attributes.
        if xml.count('</definedNames>') != 1:
            raise ValueError('Expected a single existing definedNames section; inspect this source first')
        changed = xml.replace('</definedNames>',payload+'</definedNames>',1).encode('utf-8')
        parsed = ET.fromstring(changed)
        if len(parsed.findall('s:definedNames/s:definedName',ns)) != len(tree.findall('s:definedNames/s:definedName',ns))+len(fields):
            raise ValueError('Name insertion failed')
        destination.parent.mkdir(parents=True,exist_ok=True)
        with ZipFile(destination,'w') as output:
            output.comment=original.comment
            for info in original.infolist():
                output.writestr(info,changed if info.filename=='xl/workbook.xml' else original.read(info.filename))
    with ZipFile(source) as original, ZipFile(destination) as output:
        if original.namelist()!=output.namelist(): raise ValueError('Package parts changed')
        if [p for p in original.namelist() if original.read(p)!=output.read(p)]!=['xl/workbook.xml']:
            raise ValueError('Unexpected package mutation')
    if sha256(source.read_bytes()).hexdigest()!=manifest['sha256']:
        raise ValueError('Source changed during naming')
    return dict(names_added=len(fields),source_sha256=manifest['sha256'],
                output_sha256=sha256(destination.read_bytes()).hexdigest(),
                changed_parts=['xl/workbook.xml'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('destination',type=Path)
    args=parser.parse_args()
    print(json.dumps(bind(args.source,json.loads(args.manifest.read_text(encoding='utf-8')),args.destination),indent=2))
