from pathlib import Path
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from qa.models import Machine, WorkbookTemplate
from qa.workbook_services import ensure_workspace, mutate_template, private_path


class Command(BaseCommand):
    help='Provision workbook folders and initial monthly/annual golden copies without changing supplied files.'

    def add_arguments(self,parser):
        parser.add_argument('--monthly',default='outputs/01a1eaec-87d7-7953-a5f3-b58413208a05/Purple_Monthly_Updated2_Named.xlsx')
        parser.add_argument('--annual',default='Truebeam1_AnnualQA_2025_Final.xlsx')

    def handle(self,*args,**options):
        admin=get_user_model().objects.filter(is_superuser=True,is_active=True).order_by('pk').first()
        if not admin:raise CommandError('Create an administrator before publishing initial golden files.')
        private_path('golden').mkdir(parents=True,exist_ok=True)
        for machine in Machine.objects.filter(is_deleted=False,site__is_deleted=False).select_related('site'):
            ensure_workspace(machine)
        for frequency in ['monthly','annual']:
            if WorkbookTemplate.objects.filter(machine__isnull=True,frequency=frequency).exists():continue
            source=Path(options[frequency]);source=source if source.is_absolute() else settings.BASE_DIR/source
            if not source.is_file():raise CommandError(f'{frequency.title()} source workbook not found. Supply --{frequency}.')
            mutate_template(admin,'add',name=frequency.title()+' golden template',frequency=frequency,
                data=source.read_bytes(),filename=source.name,reason='Initial supplied workbook; exact source copy. Annual tracking is not yet configured.' if frequency=='annual' else 'Initial monthly workbook designated golden by the user on November 19, 2026.')
        self.stdout.write('Golden workbooks and per-linac folders ready. Existing records were not overwritten.')
