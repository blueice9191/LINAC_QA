from decimal import Decimal
from django.test import SimpleTestCase, TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from .calculations import output_result
from .models import Site, Machine, GoldenTemplate, BaselineVersion, QASession, AuditEvent
from .services import start_session, save_section, change_baseline

class OutputTests(SimpleTestCase):
    def test_source_monthly_6x(self):
        result = output_result({'raw': '1.0913', 'tg51': '1.001'}, ['1.0929', '1.0924', ''], '19.8', '758.5', {'temperature': '19.2', 'pressure': '762.4'})
        # Independent ratio of monthly/baseline environmental factors and readings.
        expected = Decimal('1.09265') / Decimal('1.0913') * (Decimal('293.0') / Decimal('292.4')) * (Decimal('762.4') / Decimal('758.5')) * Decimal('1.001')
        self.assertAlmostEqual(Decimal(result['output']), expected, places=24)
        self.assertEqual(result['status'], 'Pass')

    def test_missing_zero_and_exact_boundaries(self):
        baseline = {'temperature': '20', 'pressure': '760'}
        energy = {'raw': '1', 'tg51': '1'}
        for reading, status in [('1.02', 'Pass'), ('0.98', 'Pass'), ('1.020001', 'Fail'), ('0', 'Fail'), ('-1', 'Fail')]:
            self.assertEqual(output_result(energy, [reading], '20', '760', baseline)['status'], status)
        self.assertEqual(output_result(energy, [], '20', '760', baseline)['status'], 'Incomplete')
        self.assertEqual(output_result(energy, ['1'], '20', '0', baseline)['status'], 'Invalid')
        with self.assertRaises(ValueError): output_result(energy, ['NaN'], '20', '760', baseline)

class WorkflowTests(TestCase):
    def setUp(self):
        U = get_user_model()
        self.user = U.objects.create_user('physicist', password='test-example-pass')
        self.other = U.objects.create_user('observer', password='test-example-pass')
        self.site = Site.objects.create(name='Test site')
        self.machine = Machine.objects.create(site=self.site, name='Test accelerator', serial='TEST')
        self.machine.users.add(self.user)
        self.template = GoldenTemplate.objects.create(name='Monthly', frequency='monthly')
        self.baseline = BaselineVersion.objects.create(machine=self.machine, template=self.template, version=1, config={'energies': ['6X'], 'sections': []}, reason='Test', created_by=self.user)

    def test_permission_and_snapshot(self):
        from datetime import date
        with self.assertRaises(PermissionDenied): start_session(self.other, self.baseline, date.today(), [])
        session = start_session(self.user, self.baseline, date.today(), [])
        change_baseline(self.user, self.baseline, {'energies': ['10X']}, 'Changed energy')
        session.refresh_from_db()
        self.assertEqual(session.snapshot['energies'], ['6X'])
        self.assertEqual(AuditEvent.objects.count(), 2)

    def test_editor_lock_and_stale_save(self):
        from datetime import date
        from django.utils import timezone
        session = start_session(self.user, self.baseline, date.today(), [])
        save_section(self.user, session.pk, 1, 'safety', {'result': 'Pass'}, True, timezone.now())
        with self.assertRaises(ValidationError): save_section(self.user, session.pk, 1, 'safety', {}, False, timezone.now())
        with self.assertRaises(PermissionDenied): save_section(self.other, session.pk, 2, 'safety', {}, False, timezone.now())
        session.refresh_from_db()
        session.state = 'locked'
        session.save()
        with self.assertRaises(ValidationError): save_section(self.user, session.pk, 2, 'safety', {}, False, timezone.now())

    def test_audit_and_versions_are_immutable(self):
        from django.db import DatabaseError, transaction
        from .services import audit
        event = audit(self.user,'test','test:1',after={'value':1})
        with self.assertRaises(DatabaseError), transaction.atomic():
            AuditEvent.objects.filter(pk=event.pk).update(after={'value':2})
        with self.assertRaises(DatabaseError), transaction.atomic():
            BaselineVersion.objects.filter(pk=self.baseline.pk).delete()
        self.assertEqual(AuditEvent.objects.get(pk=event.pk).after,{'value':1})

    def test_lock_reopen_keeps_prior_revision(self):
        from datetime import date
        from django.utils import timezone
        from .services import lock_session, unlock_session
        from .models import LockedRevision
        b = change_baseline(self.user,self.baseline,{'sections':[{'key':'safety','implemented':True}]},'Synthetic lock test')
        s = start_session(self.user,b,date.today(),[])
        save_section(self.user,s.pk,1,'safety',{'result':'Pass'},True,timezone.now())
        lock_session(self.user,s.pk,2,'Evaluation participant','')
        admin=get_user_model().objects.create_superuser('reviewer',password='example-pass-review')
        with self.assertRaises(PermissionDenied): unlock_session(self.user,s.pk,'Correction')
        with self.assertRaises(ValidationError): unlock_session(admin,s.pk,'')
        unlock_session(admin,s.pk,'Correct transcription')
        save_section(self.user,s.pk,4,'safety',{'result':'Fail'},True,timezone.now())
        lock_session(self.user,s.pk,5,'Evaluation participant','')
        revisions=list(LockedRevision.objects.filter(session=s).order_by('revision'))
        self.assertEqual(len(revisions),2)
        self.assertEqual(revisions[0].payload['entries'][0]['data']['result'],'Pass')
        self.assertEqual(revisions[1].payload['entries'][0]['data']['result'],'Fail')

class ScreenTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        call_command('seed_demo', no_credentials_file=True, verbosity=0)
        self.user = get_user_model().objects.get(username='physicist')
        self.client.force_login(self.user)

    def test_pages_and_output_save(self):
        from .services import start_session
        from datetime import date
        machine = Machine.objects.first()
        b = BaselineVersion.objects.filter(template__frequency='monthly').first()
        s = start_session(self.user,b,date.today(),[])
        for url in ['/',f'/machines/{machine.pk}/new/',f'/machines/{machine.pk}/baseline/monthly/',
            f'/sites/{machine.site_id}/instruments/',f'/sessions/{s.pk}/',f'/sessions/{s.pk}/section/output/',
            f'/sessions/{s.pk}/section/safety/',f'/sessions/{s.pk}/report/']:
            with self.subTest(url=url): self.assertEqual(self.client.get(url).status_code,200)
        data = {'revision':1,'temperature':'19.8','pressure':'758.5','measured_at':'2026-11-17T12:00','energy-0_0':'1.0929','energy-0_1':'1.0924'}
        self.assertEqual(self.client.post(f'/sessions/{s.pk}/section/output/',data).status_code,302)
        self.assertContains(self.client.get(f'/sessions/{s.pk}/section/output/'),'1.0095')
        s.refresh_from_db()
        self.assertEqual(s.revision,2)
        saved=s.entries.get(key='output').data['_computed']
        self.assertEqual(saved['version'],'monthly-output-v1')
        self.assertEqual(saved['results']['energy-0']['status'],'Pass')
        data['complete']='on'
        data['revision']=2
        self.assertContains(self.client.post(f'/sessions/{s.pk}/section/output/',data),'Measure every active energy')
        self.assertEqual(self.client.get('/configuration/accounts/').status_code,200)

    def test_administrator_pages(self):
        self.client.force_login(get_user_model().objects.get(username='admin'))
        for url in ['/configuration/accounts/','/configuration/templates/']:
            with self.subTest(url=url): self.assertEqual(self.client.get(url).status_code,200)

    def test_unassigned_machine_and_foreign_session(self):
        from datetime import date
        from .services import start_session
        machine = Machine.objects.first()
        b = BaselineVersion.objects.filter(template__frequency='monthly').first()
        s = start_session(self.user,b,date.today(),[])
        outsider = get_user_model().objects.create_user('outsider')
        self.client.force_login(outsider)
        for url in [f'/sessions/{s.pk}/',f'/sessions/{s.pk}/report/',f'/machines/{machine.pk}/baseline/monthly/',f'/sites/{machine.site_id}/instruments/']:
            self.assertEqual(self.client.get(url).status_code,403)
