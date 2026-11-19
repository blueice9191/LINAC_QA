from datetime import date
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.exceptions import ValidationError
from django.db import connection
from django.test import TestCase
from .models import Machine, BaselineVersion, QASession, SectionEntry
from .services import start_session


class RetiredPageTests(TestCase):
    def setUp(self):
        call_command('seed_demo', no_credentials_file=True, verbosity=0)
        self.admin=get_user_model().objects.get(username='admin')
        self.user=get_user_model().objects.get(username='physicist')
        self.machine=Machine.objects.first()
        self.baseline=BaselineVersion.objects.filter(template__frequency='monthly').first()
        self.client.force_login(self.admin)

    def test_pages_and_selection_routes_are_removed(self):
        for path in ['/instruments/', '/sites/1/instruments/', '/sites/1/instruments/1/',
                     '/configuration/mapping-review/', '/sessions/1/section/output/instruments/']:
            self.assertEqual(self.client.get(path).status_code,404,path)
            self.assertEqual(self.client.post(path,{'name':'forged'}).status_code,404,path)
        home=self.client.get('/')
        self.assertNotContains(home,'Mapping review')
        self.assertNotContains(home,'>Instruments<')
        self.assertContains(home,'Linac &amp; User')

    def test_inventory_tables_removed_and_seed_does_not_recreate_them(self):
        tables=connection.introspection.table_names()
        self.assertNotIn('qa_instrument',tables)
        self.assertNotIn('qa_calibrationversion',tables)
        self.assertIn('qa_auditevent',tables)
        self.assertIn('qa_qasession',tables)
        from django.contrib.contenttypes.models import ContentType
        self.assertFalse(ContentType.objects.filter(app_label='qa',model__in=['instrument','calibrationversion']).exists())

    def test_new_legacy_session_does_not_require_web_instruments(self):
        self.client.force_login(self.user)
        page=self.client.get(f'/machines/{self.machine.pk}/new/')
        self.assertNotContains(page,'Electrometer')
        self.assertNotContains(page,'Manage site instruments')
        response=self.client.post(f'/machines/{self.machine.pk}/new/',
            {'frequency':'monthly','period':'2026-11-18','qa_date':'2026-11-18'})
        self.assertEqual(response.status_code,302)
        self.assertEqual(QASession.objects.get().snapshot['instruments'],[])
        with self.assertRaises(ValidationError):
            start_session(self.user,self.baseline,date(2026,11,1),[{'name':'forged selection'}])

    def test_historical_instrument_snapshots_stay_readable_without_inventory(self):
        snapshot={'kind':'chamber','name':'Historical chamber','serial':'ARCHIVE',
            'date':'2026-01-01','due_date':'2026-11-30',
            'selected_range':{'parameter':'N_D,W_60','factor':'5.2','unit':'cGy/nC','r_cav':'0'}}
        session=start_session(self.user,self.baseline,date(2026,11,1),[])
        session.snapshot['instruments']=[snapshot];session.save()
        SectionEntry.objects.create(session=session,key='output',instruments=[snapshot],
            instrument_date=date(2026,11,18),updated_by=self.user)
        self.client.force_login(self.user)
        self.assertContains(self.client.get(f'/sessions/{session.pk}/report/'),'Historical chamber')
        page=self.client.get(f'/sessions/{session.pk}/section/output/')
        self.assertContains(page,'Recorded instrument snapshot')
        self.assertNotContains(page,'Choose instruments')
        session.refresh_from_db()
        self.assertEqual(session.snapshot['instruments'],[snapshot])
