from datetime import date
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError,PermissionDenied
from django.db import DatabaseError,transaction
from django.test import TestCase
from .models import Site,Machine,WorkbookImport,WorkbookCompletion
from .workbook_services import mutate_template,latest_version
from .workbook_qa_services import start_workbook,upload_workbook
from .workbook_import_services import import_revision
from .workbook_trend_services import complete_revision,monthly_dataset
from .test_workbook_extraction import named_workbook,sample_catalog


class CompletedMonthlyDatasetTests(TestCase):
    def setUp(self):
        self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.enterContext(TemporaryDirectory())))
        U=get_user_model();self.admin=U.objects.create_superuser('trend-admin',password='TrendCheck!543')
        self.user=U.objects.create_user('trend-editor',password='TrendCheck!543');self.peer=U.objects.create_user('trend-peer',password='TrendCheck!543')
        self.outside=U.objects.create_user('trend-outside',password='TrendCheck!543')
        self.site=Site.objects.create(name='Site');self.site.members.add(self.user,self.peer)
        self.machine=Machine.objects.create(site=self.site,name='Linac',serial='123');self.machine.users.add(self.user,self.peer)
        golden=mutate_template(self.admin,'add',name='Golden',frequency='monthly',data=named_workbook(),filename='Master.xlsx',reason='Test')
        self.master=mutate_template(self.user,'inherit',template_id=golden.pk,revision=1,machine_id=self.machine.pk,name='Master',reason='Test')
        self.enterContext(patch('qa.workbook_import_services.current_catalog',return_value=sample_catalog()))

    def make_run(self,month=11,day=3,user=None):
        return start_workbook(user or self.user,machine_id=self.machine.pk,source_id=latest_version(self.master).pk,
            period=date(2026,month,1),run_date=date(2026,month,day),label=f'Trial {month}/{day}')

    def returned(self,record):
        record.refresh_from_db()
        upload_workbook(self.admin,record_id=record.pk,revision=record.revision,data=named_workbook(),filename='Saved.xlsx',reason='Synthetic trial',excel_saved=True)
        record.refresh_from_db();return import_revision(self.admin,record_id=record.pk,version_id=record.file_versions.order_by('-number').first().pk)

    def complete(self,record,imported=None,**kwargs):
        record.refresh_from_db();values={'record_id':record.pk,'revision':record.revision,'import_id':(imported or record.file_versions.order_by('-number').first().imports.latest('pk')).pk,'reason':'Reviewed synthetic trial','acknowledged':True}
        values.update(kwargs);return complete_revision(self.admin,**values)

    def dataset(self,**kwargs):
        values={'machine_id':self.machine.pk,'from_month':date(2026,3,1),'to_month':date(2026,11,1)};values.update(kwargs)
        return monthly_dataset(self.user,**values)[1]

    def test_inclusive_months_include_repeats_and_any_performer_not_section_date(self):
        records=[self.make_run(2),self.make_run(3),self.make_run(11),self.make_run(11,25,self.peer),self.make_run(12)]
        for record in records:self.complete(record,self.returned(record))
        selected=self.dataset();self.assertEqual([c.record_id for c in selected],[r.pk for r in records[1:4]])
        self.assertEqual(len({c.record.editor_id for c in selected}),2)
        self.assertEqual(selected[0].imported.payload['fields']['QA_Monthly_META_0001']['value'],'1900-01-01')

    def test_latest_completed_revision_selected_once_and_new_draft_does_not_replace_it(self):
        record=self.make_run();initial=self.complete(record,self.returned(record))
        newer=self.returned(record)
        self.assertEqual([c.pk for c in self.dataset()],[initial.pk])
        updated=self.complete(record,newer)
        self.assertEqual([c.pk for c in self.dataset()],[updated.pk]);self.assertEqual(updated.previous_id,initial.pk)
        initial.refresh_from_db();self.assertNotEqual(initial.imported.revision_id,updated.imported.revision_id)
        with self.assertRaises(ValidationError):self.complete(record,newer)

    def test_missing_ack_wrong_machine_stale_or_initial_file_cannot_complete(self):
        record=self.make_run()
        with self.assertRaises(ValidationError):self.complete(record,imported=type('X',(),{'pk':999})())
        imported=self.returned(record)
        with self.assertRaises(ValidationError):self.complete(record,imported,acknowledged=False)
        with self.assertRaises(ValidationError):self.complete(record,imported,revision=1)
        payload=imported.payload|{'identity_mismatch':True}
        mismatch=WorkbookImport.objects.create(revision=imported.revision,mapping=imported.mapping,payload=payload,created_by=self.admin)
        with self.assertRaises(ValidationError):self.complete(record,mismatch)
        self.assertFalse(WorkbookCompletion.objects.exists())

    def test_permissions_invalid_ranges_and_immutable_completion_history(self):
        record=self.make_run();imported=self.returned(record)
        record.refresh_from_db()
        with self.assertRaises(PermissionDenied):complete_revision(self.peer,record_id=record.pk,revision=record.revision,import_id=imported.pk,reason='Forged',acknowledged=True)
        with self.assertRaises(PermissionDenied):monthly_dataset(self.outside,machine_id=self.machine.pk,from_month=date(2026,3,1),to_month=date(2026,11,1))
        with self.assertRaises(ValidationError):self.dataset(from_month=date(2026,12,1))
        self.assertEqual(self.dataset(),[])
        completed=self.complete(record,imported)
        with self.assertRaises(DatabaseError),transaction.atomic():WorkbookCompletion.objects.filter(pk=completed.pk).update(reason='Changed')
