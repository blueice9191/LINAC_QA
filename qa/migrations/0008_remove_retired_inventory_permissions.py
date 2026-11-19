"""Remove only the retired inventory content types and permission rows."""
from django.conf import settings
from django.db import migrations


def retire_permissions(apps, schema_editor):
    db=schema_editor.connection.alias
    ContentType=apps.get_model('contenttypes','ContentType')
    Permission=apps.get_model('auth','Permission')
    Group=apps.get_model('auth','Group')
    User=apps.get_model(*settings.AUTH_USER_MODEL.split('.'))
    Audit=apps.get_model('qa','AuditEvent')
    content_types=ContentType.objects.using(db).filter(app_label='qa',model__in=['instrument','calibrationversion'])
    rows=list(content_types.order_by('pk').values())
    if not rows: return
    permissions=Permission.objects.using(db).filter(content_type_id__in=[r['id'] for r in rows])
    permission_rows=list(permissions.order_by('pk').values())
    ids=[r['id'] for r in permission_rows]
    actor=User.objects.using(db).order_by('pk').values_list('pk',flat=True).first()
    if actor is None: raise RuntimeError('An account is required to attribute the permission archive.')
    Audit.objects.using(db).create(actor_id=actor,action='instrument.permissions_archived',target='inventory:retired_permissions',
        after={'content_types':rows,'permissions':permission_rows,
               'group_permissions':list(Group.permissions.through.objects.using(db).filter(permission_id__in=ids).values()),
               'user_permissions':list(User.user_permissions.through.objects.using(db).filter(permission_id__in=ids).values())},
        reason='Migration archive of obsolete inventory authorization metadata; retained account is technical attribution, not an interactive permission change.')
    content_types.delete()


class Migration(migrations.Migration):
    dependencies=[('qa','0007_retire_instrument_inventory')]
    operations=[migrations.RunPython(retire_permissions)]
