"""Confirmed data deletion with a rollback-safe managed-file journal."""
from pathlib import Path
import uuid
from django.core.exceptions import PermissionDenied,ValidationError
from django.db import connection,transaction
from .models import Machine,WorkbookQARecord,TrendReportSnapshot,SavedReportSource,LegacyWorkbookArchive
from .workbook_qa_services import authorize_run
from .workbook_trend_services import authorize_history_machine
from .workbook_services import private_path
from .services import audit


def source_ids(report):return {r['saved_source'] for r in report.payload.get('runs',[]) if r.get('saved_source')}


def affected_reports(record):
    related=set(record.report_sources.values_list('pk',flat=True))
    return [r for r in TrendReportSnapshot.objects.filter(machine=record.machine).select_related('created_by').order_by('pk')
        if any(row.get('id')==record.pk or row.get('saved_source') in related for row in r.payload.get('runs',[]))]


def deletion_token(record,reports):
    from hashlib import sha256
    return sha256((str(record.pk)+':'+','.join(str(r.pk) for r in reports)).encode()).hexdigest()


class FileJournal:
    def __init__(self):self.moved=[];self.folder=private_path('_History/.deleting/'+uuid.uuid4().hex)
    def stage(self,relative):
        if not relative:return
        original=private_path(relative)
        if not original.exists():return
        if not original.is_file():raise ValidationError('Deletion expected a managed file, not a directory.')
        self.folder.mkdir(parents=True,exist_ok=True);target=self.folder/str(len(self.moved))
        try:original.replace(target)
        except OSError as exc:raise ValidationError('Close this spreadsheet in Excel before deleting it. No records were deleted.') from exc
        self.moved.append((original,target))
    def restore(self):
        for original,target in reversed(self.moved):
            if target.exists():target.replace(original)
        try:self.folder.rmdir()
        except OSError:pass
    def finish(self):
        for original,target in self.moved:
            target.unlink(missing_ok=True)
            try:original.parent.rmdir()
            except OSError:pass
        try:self.folder.rmdir()
        except OSError:pass


def _purge_reports(reports,journal):
    ids={r.pk for r in reports};sources=set().union(*(source_ids(r) for r in reports)) if reports else set()
    remaining=TrendReportSnapshot.objects.exclude(pk__in=ids)
    for report in remaining:sources-=source_ids(report)
    for source in SavedReportSource.objects.filter(pk__in=sources):journal.stage(source.relative_path)
    TrendReportSnapshot.objects.filter(pk__in=ids).delete()
    SavedReportSource.objects.filter(pk__in=sources).delete()


def delete_qa(user,pk,*,confirmed,token):
    journal=FileJournal()
    try:
        with transaction.atomic():
            initial=WorkbookQARecord.objects.get(pk=pk)
            Machine.objects.select_for_update().get(pk=initial.machine_id)
            record=WorkbookQARecord.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=pk)
            authorize_run(user,record)
            if not user.is_superuser and record.editor_id!=user.pk:raise PermissionDenied('You can delete only QA spreadsheets you created.')
            reports=affected_reports(record)
            if not confirmed or token!=deletion_token(record,reports):raise ValidationError('Review and confirm deletion again; the affected reports may have changed.')
            with connection.cursor() as c:c.execute("SELECT set_config('qa.history_purge','on',true)")
            _purge_reports(reports,journal)
            for source in record.report_sources.all():journal.stage(source.relative_path)
            record.report_sources.all().delete()
            for archived in LegacyWorkbookArchive.objects.filter(record=record,kind='revision'):journal.stage(archived.data.get('relative_path'))
            owned_mappings={r.data['mapping_id'] for r in LegacyWorkbookArchive.objects.filter(record=record,kind='import')}
            LegacyWorkbookArchive.objects.filter(record=record).delete()
            referenced={r.data['mapping_id'] for r in LegacyWorkbookArchive.objects.filter(kind='import')}
            LegacyWorkbookArchive.objects.filter(kind='mapping',legacy_id__in=owned_mappings-referenced).delete()
            journal.stage(record.working_path)
            audit(user,'workbook_qa.deleted',f'workbook-qa:{record.pk}',before={'label':record.label,'machine':record.machine_id,'reports':[r.pk for r in reports]},reason='Confirmed deletion including dependent reports and their sources.')
            record.delete()
            with connection.cursor() as c:c.execute("SELECT set_config('qa.history_purge','off',true)")
            transaction.on_commit(journal.finish,robust=True)
    except Exception:
        journal.restore();raise


def delete_report(user,pk,*,confirmed):
    journal=FileJournal()
    try:
        with transaction.atomic():
            initial=TrendReportSnapshot.objects.get(pk=pk)
            Machine.objects.select_for_update().get(pk=initial.machine_id)
            report=TrendReportSnapshot.objects.select_for_update(of=('self',)).select_related('machine__site').get(pk=pk)
            authorize_history_machine(user,report.machine)
            if report.created_by_id!=user.pk:raise PermissionDenied('You can delete only reports you created.')
            if not confirmed:raise ValidationError('Confirm report deletion.')
            with connection.cursor() as c:c.execute("SELECT set_config('qa.history_purge','on',true)")
            audit(user,'trend_report.deleted',f'trend-report:{report.pk}',before={'machine':report.machine_id,'from':str(report.from_month),'to':str(report.to_month)},reason='User-confirmed report and dedicated-source deletion.')
            _purge_reports([report],journal)
            with connection.cursor() as c:c.execute("SELECT set_config('qa.history_purge','off',true)")
            transaction.on_commit(journal.finish,robust=True)
    except Exception:
        journal.restore();raise
