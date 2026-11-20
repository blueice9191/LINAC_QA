from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('qa','0011_monthly_workbook_runs')]
    operations=[migrations.RunSQL(
        'CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON qa_workbookqarevision FOR EACH ROW EXECUTE FUNCTION qa_reject_history_change();',
        'DROP TRIGGER immutable_history ON qa_workbookqarevision;')]
