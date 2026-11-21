from django.db import migrations

def remove_obsolete_permissions(apps,schema_editor):
    apps.get_model('contenttypes','ContentType').objects.filter(app_label='qa',model__in=['workbookqarevision','workbookimport','workbookcompletion','extractionmappingversion']).delete()

class Migration(migrations.Migration):
    dependencies=[('qa','0024_archive_retired_upload_workflow')]
    operations=[migrations.RunPython(remove_obsolete_permissions,migrations.RunPython.noop)]
