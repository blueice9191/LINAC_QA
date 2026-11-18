from django.db import migrations

SQL = """
CREATE FUNCTION qa_guard_assignment_request() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'DELETE' THEN
    RAISE EXCEPTION 'Assignment requests are historical records and cannot be deleted';
  END IF;
  IF NEW.user_id IS DISTINCT FROM OLD.user_id
     OR NEW.requested_by_id IS DISTINCT FROM OLD.requested_by_id
     OR NEW.baseline IS DISTINCT FROM OLD.baseline
     OR NEW.desired IS DISTINCT FROM OLD.desired
     OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
    RAISE EXCEPTION 'Assignment request selections are immutable; submit a new request';
  END IF;
  IF OLD.status <> 'pending' OR NEW.status = 'pending'
     OR NEW.reviewed_by_id IS NULL OR NEW.reviewed_at IS NULL THEN
    RAISE EXCEPTION 'Assignment requests can only be resolved once';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER assignment_request_history BEFORE UPDATE OR DELETE ON qa_assignmentchangerequest
FOR EACH ROW EXECUTE FUNCTION qa_guard_assignment_request();
"""

class Migration(migrations.Migration):
    dependencies=[('qa','0004_assignmentchangerequest')]
    operations=[migrations.RunSQL(SQL,'DROP TRIGGER assignment_request_history ON qa_assignmentchangerequest; DROP FUNCTION qa_guard_assignment_request();')]
