"""One-time verified relocation; run as database owner after backing up."""
from hashlib import sha256
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand,CommandError
from django.db import connection,transaction
from qa.models import Site,Machine,TemplateWorkspace,WorkbookTemplateVersion,PreparationSource,PreparedWorkbook,WorkbookQARecord
from qa.workbook_services import storage_root,private_path,folder_component,ensure_site_folder,ensure_workspace
from qa.services import audit

class Command(BaseCommand):
    help='Copy existing managed files to AllSites, verify every hash, preserve rollback originals.'
    def add_arguments(self,parser):parser.add_argument('--source',required=True)
    def handle(self,*args,**options):
        from django.db.migrations.executor import MigrationExecutor
        historical=MigrationExecutor(connection).loader.project_state([('qa','0023_immutable_saved_report_sources')]).apps
        WorkbookQARevision=historical.get_model('qa','WorkbookQARevision')
        WorkbookTemplateVersion=historical.get_model('qa','WorkbookTemplateVersion')
        WorkbookQARecord=historical.get_model('qa','WorkbookQARecord')
        PreparationSource=historical.get_model('qa','PreparationSource')
        PreparedWorkbook=historical.get_model('qa','PreparedWorkbook')
        if 'qa_workbookqarevision' not in connection.introspection.table_names():raise CommandError('Legacy storage migration already completed; no upload tables remain.')
        if WorkbookQARecord.objects.filter(working_path__isnull=False).exists():raise CommandError('Working copies already exist; refusing to repeat storage relocation.')
        old=Path(options['source']).resolve();new=storage_root()
        if old==new or not old.is_dir():raise CommandError('Choose the existing, different managed source folder.')
        copies=[];count=0
        def copy(relative,destination,digest,size):
            nonlocal count
            source=(old/relative).resolve()
            if not source.is_relative_to(old):raise CommandError('Unsafe source path.')
            data=source.read_bytes()
            if len(data)!=size or sha256(data).hexdigest()!=digest:raise CommandError('A retained source is missing or changed: '+relative)
            target=private_path(destination)
            if target.exists():
                if target.read_bytes()!=data:raise CommandError('Refusing to overwrite different bytes: '+destination)
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open('xb') as f:f.write(data)
                copies.append(target)
            if sha256(target.read_bytes()).hexdigest()!=digest:raise CommandError('Relocation verification failed.')
            count+=1
            return target
        try:
            with transaction.atomic():
                # Location-only historical migration. Immutable content/hashes/IDs remain unchanged.
                tables=[M._meta.db_table for M in [WorkbookTemplateVersion,WorkbookQARevision,PreparationSource,PreparedWorkbook]]
                with connection.cursor() as c:
                    for table in tables:c.execute('ALTER TABLE '+table+' DISABLE TRIGGER immutable_history')
                for site in Site.objects.filter(is_deleted=False).order_by('pk'):ensure_site_folder(site)
                for workspace in TemplateWorkspace.objects.select_related('machine__site').order_by('pk'):
                    machine=workspace.machine;parent=ensure_site_folder(machine.site)
                    desired=parent+'/'+folder_component(machine.name)
                    if TemplateWorkspace.objects.filter(relative_folder__iexact=desired).exclude(pk=workspace.pk).exists() or private_path(desired).exists():desired+=f'__l{machine.pk}'
                    workspace.relative_folder=desired;workspace.save(update_fields=['relative_folder'])
                    private_path(desired+'/LinacTemplates').mkdir(parents=True,exist_ok=True)
                for machine in Machine.objects.filter(is_deleted=False,site__is_deleted=False):ensure_workspace(machine)
                for version in WorkbookTemplateVersion.objects.select_related('template__machine__site').order_by('pk'):
                    template=version.template
                    parent=ensure_workspace(template.machine).relative_folder+'/LinacTemplates' if template.machine_id else 'GoldenTemplates'
                    relative=f'{parent}/{folder_component(template.name)}_T{template.pk}_v{version.number:04d}.xlsx'
                    copy(version.relative_path,relative,version.sha256,version.size)
                    WorkbookTemplateVersion.objects.filter(pk=version.pk).update(relative_path=relative)
                for Model in [WorkbookQARevision,PreparationSource,PreparedWorkbook]:
                    for version in Model.objects.order_by('pk'):
                        relative='_History/'+version.relative_path
                        copy(version.relative_path,relative,version.sha256,version.size)
                        Model.objects.filter(pk=version.pk).update(relative_path=relative)
                for record in WorkbookQARecord.objects.select_related('machine__site','source_version').filter(working_path__isnull=True).order_by('pk'):
                    version=WorkbookQARevision.objects.filter(record_id=record.pk).order_by('-number').first()
                    if not version:continue
                    data=private_path(version.relative_path).read_bytes()
                    parent=ensure_workspace(record.machine).relative_folder
                    stem=f'{record.source_version.template.frequency.title()}_{record.run_date:%Y_%m_%d}';number=1
                    while True:
                        relative=parent+'/'+stem+(f'_No{number}' if number>1 else '')
                        folder=private_path(relative)
                        try:folder.mkdir();break
                        except FileExistsError:number+=1
                    record.working_path=relative+'/QA.xlsx';target=private_path(record.working_path);target.write_bytes(data);copies.append(target)
                    record.frequency=record.source_version.template.frequency
                    record.initial_sha256=sha256(data).hexdigest()
                    # Existing completed/returned runs remain eligible; initial copies remain excluded.
                    record.initial_mtime_ns=0 if version.returned else target.stat().st_mtime_ns
                    record.save(update_fields=['working_path','frequency','initial_sha256','initial_mtime_ns'])
                private_path('Logo').mkdir(exist_ok=True);private_path('GoldenTemplates').mkdir(exist_ok=True)
                with connection.cursor() as c:
                    for table in tables:c.execute('ALTER TABLE '+table+' ENABLE TRIGGER immutable_history')
                from django.contrib.auth import get_user_model
                actor=get_user_model().objects.filter(is_superuser=True,is_active=True).order_by('pk').first()
                if actor:audit(actor,'storage.relocated','managed-storage',after={'root':str(new),'verified_files':count,'rollback_source':str(old)},reason='User-requested AllSites hierarchy; exact retained bytes verified.')
        except Exception:
            for path in copies:path.unlink(missing_ok=True)
            raise
        self.stdout.write(self.style.SUCCESS(f'Relocated {count} retained files with matching hashes; working copies provisioned. Originals retained at {old}.'))
