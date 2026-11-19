from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('qa','0009_workbooktemplate_workbooktemplateversion_and_more')]
    operations=[migrations.RunSQL(
        'CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON qa_workbooktemplateversion FOR EACH ROW EXECUTE FUNCTION qa_reject_history_change();',
        'DROP TRIGGER immutable_history ON qa_workbooktemplateversion;')]
