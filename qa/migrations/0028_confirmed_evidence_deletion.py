from django.db import migrations
FORWARD="""CREATE OR REPLACE FUNCTION qa_reject_history_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' AND TG_TABLE_NAME IN ('qa_trendreportsnapshot','qa_savedreportsource','qa_legacyworkbookarchive') AND current_setting('qa.history_purge',true)='on' THEN RETURN OLD; END IF;
 RAISE EXCEPTION 'Historical rows are immutable; use the authorized confirmed deletion workflow';
END; $$;"""
REVERSE="""CREATE OR REPLACE FUNCTION qa_reject_history_change() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Historical rows are immutable; create a new version'; END; $$;"""
class Migration(migrations.Migration):
    dependencies=[('qa','0027_project_local_storage')]
    operations=[migrations.RunSQL(FORWARD,REVERSE)]
