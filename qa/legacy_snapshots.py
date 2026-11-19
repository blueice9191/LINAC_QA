"""Display-only support for instrument metadata retained in historical QA snapshots."""
import calendar
from datetime import date

def calibration_status(due,on):
    if isinstance(due,str): due=date.fromisoformat(due) if due else None
    if not due: return {'level':'unknown','label':'Due date not recorded','due':None}
    year,month=(due.year-1,12) if due.month==1 else (due.year,due.month-1)
    warning_start=date(year,month,min(due.day,calendar.monthrange(year,month)[1]))
    if on>due: level,label='red','Past due'
    elif on>=warning_start: level,label='yellow','Due within one month'
    else: level,label='normal','In date'
    return {'level':level,'label':label,'due':due}

def snapshot_display(instruments,on):
    return [dict(item,status=calibration_status(item.get('due_date'),on)) for item in instruments]

def worksheet_date(session,entry=None):
    from django.utils import timezone
    if entry and entry.instrument_date: return entry.instrument_date
    if entry and entry.measured_at: return timezone.localtime(entry.measured_at).date()
    return session.qa_date or timezone.localtime(session.created_at).date()

