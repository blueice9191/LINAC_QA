from django.db import migrations

def forwards(apps,schema_editor):
    from qa.book_storage import reorganize_books
    reorganize_books(apps=apps)

class Migration(migrations.Migration):
    atomic=False
    dependencies=[('qa','0032_qabook_workbookqarecord_book_and_more')]
    operations=[migrations.RunPython(forwards)]
