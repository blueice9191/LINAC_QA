"""Site-scoped inventory, immutable calibration versions and historical QA metadata."""
import calendar
from datetime import date
from copy import deepcopy
from django.core.exceptions import ValidationError
from django.db import transaction
from .models import Instrument, CalibrationVersion, Site
from .services import audit, require_site

RANGE_SLOTS=[('charge_1','charge','Charge range 1'),('charge_2','charge','Charge range 2'),
             ('current_1','current','Current range 1'),('current_2','current','Current range 2')]

def calibration_status(due,on):
    if isinstance(due,str): due=date.fromisoformat(due) if due else None
    if not due: return {'level':'unknown','label':'Due date not recorded','due':None}
    year,month=(due.year-1,12) if due.month==1 else (due.year,due.month-1)
    warning_start=date(year,month,min(due.day,calendar.monthrange(year,month)[1]))
    if on>due: level,label='red','Past due'
    elif on>=warning_start: level,label='yellow','Due within one month'
    else: level,label='normal','In date'
    return {'level':level,'label':label,'due':due}

def factor_options(cal):
    data=cal.coefficients
    if data.get('schema') not in (2,3): return []
    if cal.instrument.kind=='chamber':
        factor=data.get('chamber')
        return [dict(factor,key='chamber',mode='chamber',label=factor.get('parameter','Ion chamber calibration'))] if factor else []
    return data.get('ranges',[])

def selectable(cal):
    return bool(cal.due_date and factor_options(cal))

def calibration_snapshot(cal,range_key=None):
    options=factor_options(cal)
    key='chamber' if cal.instrument.kind=='chamber' else range_key
    selected=next((r for r in options if r['key']==key),None)
    if not selected or not cal.due_date: raise ValidationError('Complete the instrument calibration details before selecting it for new QA.')
    return {'kind':cal.instrument.kind,'instrument_id':cal.instrument_id,'site_id':cal.instrument.site_id,
        'name':cal.instrument.name,'serial':cal.instrument.serial,'calibration_id':cal.pk,'date':str(cal.date),
        'due_date':str(cal.due_date),'coefficients':deepcopy(cal.coefficients),'selected_range':deepcopy(selected)}

def snapshot_display(instruments,on):
    return [dict(item,status=calibration_status(item.get('due_date'),on)) for item in instruments]

def validate_instrument_selection(user,site,snapshots):
    site=Site.objects.select_for_update().get(pk=site.pk)
    require_site(user,site)
    if len(snapshots)!=2: raise ValidationError('Select one ion chamber and one electrometer.')
    refreshed=[]
    for kind in ['chamber','electrometer']:
        item=next((x for x in snapshots if x.get('kind')==kind),None)
        if not item: raise ValidationError('Select both instrument categories.')
        cal=CalibrationVersion.objects.select_related('instrument').filter(pk=item.get('calibration_id'),instrument__site=site,instrument__kind=kind,instrument__active=True).first()
        if not cal: raise ValidationError('A selected instrument is no longer available at this site.')
        latest=cal.instrument.calibrations.order_by('-created_at','-pk').first()
        if latest.pk!=cal.pk: raise ValidationError('Instrument calibration changed. Reload and select its current calibration.')
        refreshed.append(calibration_snapshot(cal,item.get('selected_range',{}).get('key')))
    return refreshed

def worksheet_date(session,entry=None):
    from django.utils import timezone
    if entry and entry.instrument_date: return entry.instrument_date
    if entry and entry.measured_at: return timezone.localtime(entry.measured_at).date()
    return session.qa_date or timezone.localtime(session.created_at).date()

@transaction.atomic
def select_worksheet_instruments(user,session_id,revision,key,snapshots,on,reset=False):
    from .models import QASession,SectionEntry
    from .services import require_editor
    session=QASession.objects.select_for_update().select_related('machine__site').get(pk=session_id)
    require_editor(user,session)
    if session.revision!=revision: raise ValidationError('This session changed in another tab. Reload before saving.')
    if key not in {s['key'] for s in session.snapshot['sections']}: raise ValidationError('Unknown worksheet.')
    snapshots=validate_instrument_selection(user,session.machine.site,snapshots)
    entry=session.entries.filter(key=key).first()
    previous=entry.instruments if entry and entry.instruments else session.snapshot.get('instruments',[])
    changed=previous!=snapshots or worksheet_date(session,entry)!=on
    if entry and entry.data and changed and not reset:
        raise ValidationError('This worksheet has saved measurements. Confirm their reset before changing instruments or the QA date.')
    before={'instruments':previous,'qa_date':str(worksheet_date(session,entry)),'data':entry.data if entry else {},'complete':entry.complete if entry else False}
    if not entry: entry=SectionEntry(session=session,key=key,updated_by=user)
    if changed and entry.data:
        entry.data={};entry.complete=False;entry.measured_at=None
    entry.instruments=snapshots;entry.instrument_date=on;entry.updated_by=user;entry.save()
    session.revision+=1;session.save()
    audit(user,'worksheet.instruments_selected',f'session:{session.pk}/{key}',before,{'instruments':snapshots,'qa_date':str(on),'measurements_reset':bool(changed and before['data'])})
    return session

def instrument_values(instrument):
    return {'site':instrument.site_id,'kind':instrument.kind,'name':instrument.name,'serial':instrument.serial,'active':instrument.active,'revision':instrument.revision}

@transaction.atomic
def save_instrument(user,site,data,instrument_id=None):
    site=Site.objects.select_for_update().get(pk=site.pk)
    require_site(user,site)
    if instrument_id:
        instrument=Instrument.objects.select_for_update().get(pk=instrument_id,site=site,active=True)
        if instrument.revision!=data['revision']: raise ValidationError('This instrument changed in another tab. Reload before saving.')
        if instrument.kind!=data['kind']: raise ValidationError('Instrument category cannot change. Add a separate instrument instead.')
        before=instrument_values(instrument)
        instrument.name,instrument.serial=data['name'],data['serial']
        instrument.revision+=1;instrument.save()
    else:
        before={}
        instrument=Instrument.objects.create(site=site,kind=data['kind'],name=data['name'],serial=data['serial'])
    latest=instrument.calibrations.order_by('-created_at','-pk').first()
    if latest:
        before['calibration']={'id':latest.pk,'date':str(latest.date),'due_date':str(latest.due_date) if latest.due_date else None,'coefficients':latest.coefficients}
    cal=CalibrationVersion.objects.create(instrument=instrument,date=data['date'],due_date=data['due_date'],coefficients=data['coefficients'],reason=data['reason'],created_by=user)
    after=instrument_values(instrument)|{'calibration':{'id':cal.pk,'date':str(cal.date),'due_date':str(cal.due_date),'coefficients':cal.coefficients}}
    audit(user,'instrument.edited' if before else 'instrument.created',f'instrument:{instrument.pk}',before,after,data['reason'])
    return instrument

@transaction.atomic
def retire_instrument(user,site,instrument_id,revision,reason):
    site=Site.objects.select_for_update().get(pk=site.pk)
    require_site(user,site)
    instrument=Instrument.objects.select_for_update().get(pk=instrument_id,site=site,active=True)
    if instrument.revision!=revision: raise ValidationError('This instrument changed in another tab. Reload before deleting.')
    if not reason.strip(): raise ValidationError('A reason is required.')
    before=instrument_values(instrument)
    instrument.active=False;instrument.revision+=1;instrument.save()
    audit(user,'instrument.deleted',f'instrument:{instrument.pk}',before,instrument_values(instrument),reason)
