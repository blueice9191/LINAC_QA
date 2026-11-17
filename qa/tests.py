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
