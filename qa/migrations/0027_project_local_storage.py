from django.db import migrations

def relocate(apps,schema_editor):
    from django.conf import settings
    from pathlib import Path
    from qa.storage_relocation import copy_tree_verified
    target=Path(settings.WORKBOOK_TEMPLATE_ROOT).resolve()
    old=settings.BASE_DIR.parent/'AllSites'
    versions=apps.get_model('qa','WorkbookTemplateVersion').objects.all()
    if target==settings.BASE_DIR/'AllSites' and versions.exists() and old.is_dir():
        copy_tree_verified(old,target)

class Migration(migrations.Migration):
    dependencies=[('qa','0026_personal_theme_and_master_working_copy')]
    operations=[migrations.RunPython(relocate,migrations.RunPython.noop)]
