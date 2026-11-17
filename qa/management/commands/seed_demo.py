from pathlib import Path
from copy import deepcopy
import secrets
import json
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from qa.models import Site, Machine, GoldenTemplate, BaselineVersion, Instrument, CalibrationVersion

MONTHLY = [('overview', 'Overview', True), ('safety', 'A. Safety tests', True),
    ('mechanical', 'B. Mechanical tests', False), ('photon', 'C. Photon tests', False), ('electron', 'D. Electron tests', False),
    ('output', 'E. Output · baseline comparison', True), ('energy', 'F. Energy · scanning', False),
    ('edw', 'G. EDW', False), ('dmlc', 'H. DMLC', False), ('isocal', 'I. ISOCal', False),
    ('imaging', 'J. Image QA', False), ('daily', 'K. Daily QA review', False)]
ANNUAL_NAMES = ['Cover', 'Equipment', 'Procedures', 'PDD condition', 'Sym&Flat', 'Photon PDDs', 'Electron PDDs',
    'Photon TG-51', 'Electron TG-51', 'Photon OF', 'Electron OF', 'Monthly Baseline', 'Linearity & Dose Rate',
    'Wedge OAF', 'Photon vs Gantry angle', 'Electron vs Gantry angle', 'Mechanical', 'MLC', 'EPID', 'CBCT Dose', 'kV Planar']

def template_config(frequency):
    if frequency == 'monthly':
        sections = [{'key': k, 'name': n, 'implemented': i} for k,n,i in MONTHLY]
    else:
        sections = [{'key': 'annual-' + str(i), 'name': n, 'implemented': False} for i,n in enumerate(ANNUAL_NAMES)]
    labels = ['6X', '6X FFF', '10X', '10X FFF', '6 MeV', '9 MeV', '12 MeV', '15 MeV', '18 MeV', '20 MeV']
    raw = ['1.0913','1.0344','1.224','1.1776','1.4181','1.7696','1.7769','1.7958','1.81435','1.8261']
    energies = [{'id': 'energy-' + str(i), 'name': n, 'active': i < 8, 'raw': r, 'tg51': ['1.001','0.998','0.999','1'][i] if i < 4 else '1',
        'depth': '10 cm' if i < 4 else ('2 cm' if i < 6 else '3 cm')} for i,(n,r) in enumerate(zip(labels,raw))]
    return {'sections': sections, 'energies': energies, 'output': {'temperature': '19.2', 'pressure': '762.4', 'tolerance': '0.02'},
        'example_data': True, 'calculation_version': 'monthly-output-v1', 'source': 'E. Output (BaselineCompare)'}

class Command(BaseCommand):
    help = 'Create clearly labeled local sample configuration without copying source measurements into new QA sessions.'
    def add_arguments(self, parser):
        parser.add_argument('--no-credentials-file', action='store_true')
    @transaction.atomic
    def handle(self, *args, **kwargs):
        U = get_user_model()
        credentials = {}
        for username, admin in [('admin', True), ('physicist', False)]:
            if not U.objects.filter(username=username).exists():
                pw = secrets.token_urlsafe(15)
                U.objects.create_user(username, password=pw, is_staff=admin, is_superuser=admin, first_name='Local administrator' if admin else 'Primary physicist')
                credentials[username] = pw
        user = U.objects.get(username='physicist')
        site, _ = Site.objects.get_or_create(name='Local evaluation site')
        site.members.add(user)
        machine, _ = Machine.objects.get_or_create(name='TrueBeam · sample 5717', site=site, defaults={'serial': '5717 (example)'})
        machine.users.add(user)
        for frequency in ['monthly', 'annual']:
            template, _ = GoldenTemplate.objects.get_or_create(name=frequency.title() + ' QA · sample', frequency=frequency, version=1,
                defaults={'config': template_config(frequency)})
            BaselineVersion.objects.get_or_create(machine=machine, template=template, version=1,
                defaults={'config': deepcopy(template.config), 'reason': 'Workbook example for local evaluation; not an approved clinical baseline.', 'created_by': user})
        for kind, name in [('chamber','A1SL · sample'),('electrometer','Standard Imaging Max 4000 · sample')]:
            instrument, created = Instrument.objects.get_or_create(site=site, kind=kind, name=name, defaults={'serial': 'EXAMPLE'})
            if created:
                CalibrationVersion.objects.create(instrument=instrument, date='2026-01-01', coefficients={'note': 'Example only. Configure actual calibration before use.'}, reason='Initial sample', created_by=user)
        if credentials and not kwargs.get('no_credentials_file'):
            destination = settings.RUNTIME / 'local-accounts.json'
            old = json.loads(destination.read_text()) if destination.exists() else {}
            destination.write_text(json.dumps(old | credentials, indent=2))
        self.stdout.write('Sample site, templates, energies and instruments ready. Local credentials are in the ignored runtime folder.')
