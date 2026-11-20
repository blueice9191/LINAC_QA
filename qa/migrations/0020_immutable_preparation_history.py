from django.db import migrations


class Migration(migrations.Migration):
    dependencies=[('qa','0019_workbook_preparation_history')]
    operations=[migrations.RunSQL(
        'CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON '+table+' FOR EACH ROW EXECUTE FUNCTION qa_reject_history_change();',
        'DROP TRIGGER immutable_history ON '+table+';') for table in ('qa_preparationsource','qa_preparedworkbook')]
