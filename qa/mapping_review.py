"""Read-only review of draft mappings against an exact local source revision."""
import hashlib
import json
import posixpath
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from zipfile import ZipFile, BadZipFile
from xml.etree import ElementTree as ET

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_GET

SOURCE = 'TrueBeam_SN5717_Monthly_After2026Annual.xlsx'
NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


def field(key, label, purpose, cells, note):
    return dict(key=key, label=label, purpose=purpose, cells=cells,
                addresses=' '.join(cells), note=note)


def review_spec(key):
    metadata = [field('date', 'Measurement date', 'Supporting information', ['B3'],
                      'Match the actual QA date; the reporting period is separate.'),
                field('performer', 'Recorded physicist', 'Supporting information', ['B4'],
                      'Workbook text is attribution, not an authenticated signature.'),
                field('machine', 'Machine identity', 'Supporting information', ['B5'],
                      'Match the selected linac before accepting an import.')]
    if key == 'safety':
        fields = [field(f'safety-{row}', label, 'Recorded status', [f'C{row}'],
                        'Proposed: track the recorded outcome over time; do not create a numeric trend or infer PASS.')
                  for row, label in [(9, 'Warning lights'), (11, 'Intercom'),
                                     (13, 'Video monitor'), (15, 'Door interlock')]]
        fields += [field(f'comment-{row}', label + ' comment', 'Supporting information', [f'E{row}'],
                         'Proposed supporting comment; a blank is not a missing measurement.')
                   for row, label in [(9, 'Warning lights'), (11, 'Intercom'),
                                      (13, 'Video monitor'), (15, 'Door interlock')]]
        return dict(key=key, sheet='A. Safety Tests', start=3, end=15, columns='ABCDE',
                    fields=fields + metadata,
                    question='Which of these four safety outcomes should we track? Should their comments be retained?',
                    verification='Source cells inspected; extraction and save/reimport are not implemented or verified.')
    if key == 'output':
        mapping = json.loads((settings.BASE_DIR / 'docs/MONTHLY_OUTPUT_MAPPING.json').read_text(encoding='utf-8'))
        fields = []
        for item in mapping['rows']:
            row = item['source_row']
            fields.append(field(f'ratio-{row}', item['energy_id'] + ' output', 'Numeric trend · ratio',
                                [f'G{row}'], 'Normalized ratio, reference 1.0. Value matched native Excel in the assessment; importer remains pending.'))
            fields.append(field(f'status-{row}', item['energy_id'] + ' recorded status', 'Recorded status',
                                [f'H{row}'], 'Retain the workbook result separately from the numeric value.'))
        fields += [field('readings', 'Individual raw readings', 'Measurement provenance',
                         [f'{col}{row}' for row in [33,34,35,36,39,40,41,42,43,44] for col in 'BCD'],
                         'Inventoried supporting measurements; blank third readings remain blank.'),
                   field('derived', 'Mean and corrected readings', 'Derived results',
                         [f'{col}{row}' for row in [33,34,35,36,39,40,41,42,43,44] for col in 'EF'],
                         'Candidate numeric series; units and import behavior still require review.'),
                   field('baseline', 'Energy, depth and baseline references', 'Reference information',
                         [f'{col}{row}' for row in range(20,30) for col in 'ABCDE'],
                         'Retain with each accepted revision; distinguish baseline changes in trends.'),
                   field('environment', 'Temperature and pressure', 'Supporting information',
                         ['B15','B16','D15','D16'], 'Baseline/current conditions in source units.'),
                   field('instruments', 'Instruments, calibration dates, phantom and bias', 'Supporting information',
                         ['B8','B9','B10','B11','F8','F9','F10','F11'],
                         'Preserve original warning policy; do not infer missing factors or due dates.'),
                   field('baseline-date', 'Baseline and QA dates', 'Supporting information',
                         ['B14','D14'], 'QA date links to B3; baseline date is a separate reference.'),
                   field('retired', 'Decommissioned energies and errors', 'Disposition / diagnostic',
                         ['G43','H43','I43','G44','H44','I44'],
                         'Retain the source errors and disposition; exclude from numeric trends.')]
        return dict(key=key, sheet='E. Output (BaselineCompare)', start=3, end=44, columns='ABCDEFGHI',
                    fields=fields + metadata,
                    question='Select a proposed field to see its cells. Tell me which items to include, change or leave as context.',
                    verification='Eight output values/statuses matched native Excel; the other fields are inventoried, not fully verified.')
    raise Http404('Worksheet is not yet ready for shared review.')


def source_grid(path, spec, expected_hash):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected_hash:
        raise ValueError('The source workbook changed. Refresh its inventory before reviewing this mapping.')
    # Read once: the hash and parsed bytes must refer to the same revision.
    from io import BytesIO
    with ZipFile(BytesIO(content)) as archive:
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(t.text or '' for t in item.findall('.//s:t', NS))
                       for item in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        sheet = next(s for s in workbook.findall('s:sheets/s:sheet', NS) if s.get('name') == spec['sheet'])
        target = rels[sheet.get(RID)]
        member = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/' + target)
        tree = ET.fromstring(archive.read(member))
        props = workbook.find('s:workbookPr', NS)
        epoch = date(1904,1,1) if props is not None and props.get('date1904') in ('1','true') else date(1899,12,30)
        dates = {'B3'} if spec['key']=='safety' else {'B3','B9','B11','B14','D14'}
        cells = {}
        for cell in tree.findall('.//s:sheetData/s:row/s:c', NS):
            address = cell.get('r'); value = cell.find('s:v', NS)
            raw = value.text if value is not None and value.text is not None else ''
            if cell.get('t') == 's': raw = strings[int(raw)] if raw else ''
            elif cell.get('t') == 'inlineStr': raw = ''.join(t.text or '' for t in cell.findall('.//s:t', NS))
            display = raw
            if address in dates and raw:
                try: display = (epoch + timedelta(days=float(raw))).strftime('%b %d, %Y')
                except (ValueError, OverflowError): pass
            elif raw and cell.get('t') not in ('s','str','inlineStr','e'):
                try: display = format(Decimal(raw), '.7g')
                except InvalidOperation: pass
            cells[address] = dict(address=address, display=display, raw=raw,
                                  error=cell.get('t')=='e', formula=cell.find('s:f', NS) is not None)
        return [dict(number=row, cells=[cells.get(f'{col}{row}', dict(address=f'{col}{row}',display='',raw=''))
                                      for col in spec['columns']]) for row in range(spec['start'],spec['end']+1)]


@login_required
@require_GET
def mapping_review(request):
    if not request.user.is_superuser:
        raise PermissionDenied('Mapping review is available to administrators during the local pilot.')
    spec = review_spec(request.GET.get('sheet','safety'))
    manifest = json.loads((settings.BASE_DIR / 'docs/MONTHLY_OUTPUT_MAPPING.json').read_text(encoding='utf-8'))
    error = None; rows = []
    try:
        rows = source_grid(settings.BASE_DIR / SOURCE, spec, manifest['source_sha256'])
    except FileNotFoundError:
        error = 'The local source workbook is unavailable. No source values can be reviewed here.'
    except (ValueError, KeyError, StopIteration, BadZipFile, ET.ParseError):
        error = 'The source workbook differs from the assessed revision or cannot be read. Refresh the assessment before relying on this mapping.'
    return render(request, 'qa/mapping_review.html', dict(spec=spec, rows=rows, source_error=error))
