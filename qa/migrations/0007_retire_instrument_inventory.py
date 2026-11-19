"""User-authorized inventory retirement; archive complete rows before dropping tables.

Rollback of inventory requires the verified pre-retirement database backup.
Existing QA snapshots and all audit/review records stay in their original tables.
"""
import json
from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import migrations


def archive_inventory(apps, schema_editor):
    db = schema_editor.connection.alias
    Instrument = apps.get_model('qa', 'Instrument')
    Calibration = apps.get_model('qa', 'CalibrationVersion')
    Audit = apps.get_model('qa', 'AuditEvent')
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))
    for instrument in Instrument.objects.using(db).order_by('pk').values():
        calibrations = list(Calibration.objects.using(db).filter(instrument_id=instrument['id']).order_by('pk').values())
        actor = calibrations[0]['created_by_id'] if calibrations else User.objects.using(db).order_by('pk').values_list('pk',flat=True).first()
        if actor is None:
            raise RuntimeError('Cannot archive inventory without an attributed account; no tables were dropped.')
        payload = json.loads(json.dumps({'schema':1, 'instrument':instrument, 'calibrations':calibrations},cls=DjangoJSONEncoder))
        Audit.objects.using(db).create(actor_id=actor, action='instrument.inventory_archived',
            target=f"instrument:{instrument['id']}", after=payload,
            reason='User authorized retirement of the web inventory on November 18, 2026. Migration archive; actor identifies the original calibration author or retained account, not an interactive deletion.')


class Migration(migrations.Migration):
    dependencies = [('qa','0006_calibrationversion_due_date_instrument_revision_and_more')]
    operations = [
        migrations.RunPython(archive_inventory),
        migrations.DeleteModel(name='CalibrationVersion'),
        migrations.DeleteModel(name='Instrument'),
    ]
