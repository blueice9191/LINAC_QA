from django.db import migrations

TABLES = ['qa_auditevent', 'qa_lockedrevision', 'qa_baselineversion', 'qa_calibrationversion', 'qa_goldentemplate']
FORWARD = """
CREATE FUNCTION qa_reject_history_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'Historical rows are immutable; create a new version'; END;
$$;
""" + '\n'.join(f'CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON {table} FOR EACH ROW EXECUTE FUNCTION qa_reject_history_change();' for table in TABLES)
REVERSE = '\n'.join(f'DROP TRIGGER immutable_history ON {table};' for table in TABLES) + '\nDROP FUNCTION qa_reject_history_change();'

class Migration(migrations.Migration):
    dependencies = [('qa','0001_initial')]
    operations = [migrations.RunSQL(FORWARD,REVERSE)]
