from copy import deepcopy
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from .models import AuditEvent, QASession, SectionEntry, LockedRevision, BaselineVersion
from .calculations import output_result

def audit(user, action, target, before=None, after=None, reason=''):
    return AuditEvent.objects.create(actor=user, action=action, target=target, before=before or {}, after=after or {}, reason=reason)

def require_machine(user, machine):
    if not user.is_superuser and not machine.users.filter(pk=user.pk).exists():
        raise PermissionDenied('This machine is not assigned to you.')

def require_site(user, site):
    if site.is_deleted: raise PermissionDenied('This site has been removed from the active directory.')
    if not user.is_superuser and not site.members.filter(pk=user.pk).exists():
        raise PermissionDenied('You do not belong to this site.')

def require_editor(user, session):
    require_machine(user, session.machine)
    if session.editor_id != user.pk:
        raise PermissionDenied('Only the primary editor may edit or lock this session.')
    if session.state == 'locked': raise ValidationError('This record is locked.')
    if session.machine.is_deleted or session.machine.site.is_deleted: raise ValidationError('This linac is no longer active. Historical QA is read-only.')

@transaction.atomic
def start_session(user, baseline, period, instruments, qa_date=None):
    require_machine(user, baseline.machine)
    if baseline.machine.is_deleted or baseline.machine.site.is_deleted: raise ValidationError('Cannot start QA for a deleted linac or site.')
    snapshot = deepcopy(baseline.config)
    if instruments:
        from .instrument_services import validate_instrument_selection
        instruments=validate_instrument_selection(user,baseline.machine.site,instruments)
    snapshot['instruments'] = instruments
    snapshot['baseline_version'] = baseline.version
    snapshot['template_version'] = baseline.template.version
    snapshot['template_name'] = baseline.template.name
    session = QASession.objects.create(machine=baseline.machine, baseline=baseline, editor=user,
        frequency=baseline.template.frequency, period=period, qa_date=qa_date or timezone.localdate(),snapshot=snapshot)
    audit(user, 'session.created', f'session:{session.pk}', after={'baseline': baseline.pk, 'snapshot': snapshot,'qa_date':str(session.qa_date)})
    return session

@transaction.atomic
def save_section(user, session_id, revision, key, data, complete, measured_at):
    session = QASession.objects.select_for_update().select_related('machine').get(pk=session_id)
    require_editor(user, session)
    if session.revision != revision: raise ValidationError('This page is out of date. Reload before saving; your changes were not applied.')
    data = deepcopy(data)
    data.pop('_computed', None)
    if key == 'output':
        computed = {}
        for energy in session.snapshot.get('energies', []):
            if not energy.get('active'): continue
            values = [data.get(energy['id']+'_'+str(i),'') for i in range(3)]
            try:
                result = output_result(energy,values,data.get('temperature'),data.get('pressure'),session.snapshot.get('output',{}))
            except ValueError as exc:
                raise ValidationError(str(exc))
            if result['status'] == 'Invalid': raise ValidationError(result['detail'])
            if complete and result['status'] == 'Incomplete': raise ValidationError('Measure every active energy before completing output.')
            computed[energy['id']] = result
        data['_computed'] = {'version':session.snapshot.get('calculation_version'), 'results':computed}
    entry = session.entries.filter(key=key).first()
    before = {'data': entry.data, 'complete': entry.complete, 'measured_at': str(entry.measured_at),'instruments':entry.instruments,'instrument_qa_date':str(entry.instrument_date)} if entry else {}
    entry, _ = SectionEntry.objects.update_or_create(session=session, key=key,
        defaults={'data': data, 'complete': complete, 'measured_at': measured_at, 'updated_by': user})
    if not entry.instruments: entry.instruments=deepcopy(session.snapshot.get('instruments',[]))
    entry.instrument_date=timezone.localtime(measured_at).date() if measured_at else session.qa_date
    entry.save(update_fields=['instruments','instrument_date'])
    session.state = 'in_progress'
    if key == 'overview':
        session.participants = data.get('participants','')
        session.second_signoff = data.get('second_signoff','')[:160]
    session.revision += 1
    session.save()
    audit(user, 'section.saved', f'session:{session.pk}/{key}', before, {'data': data, 'complete': complete, 'measured_at': str(measured_at),'instruments':entry.instruments,'instrument_qa_date':str(entry.instrument_date)})
    return session

@transaction.atomic
def change_baseline(user, baseline, config, reason):
    require_machine(user, baseline.machine)
    if baseline.machine.is_deleted or baseline.machine.site.is_deleted: raise ValidationError('Cannot change the baseline of a deleted linac or site.')
    # Serialize creation on a stable parent, not the immutable version being copied.
    type(baseline.machine).objects.select_for_update().get(pk=baseline.machine_id)
    latest = BaselineVersion.objects.filter(machine=baseline.machine, template=baseline.template).order_by('-version').first()
    if latest.pk != baseline.pk: raise ValidationError('Baseline changed. Reload before saving.')
    if not reason.strip(): raise ValidationError('A change reason is required.')
    new = BaselineVersion.objects.create(machine=baseline.machine, template=baseline.template, version=latest.version + 1,
        config=config, reason=reason, created_by=user)
    audit(user, 'baseline.versioned', f'machine:{baseline.machine_id}', baseline.config, config, reason)
    return new

@transaction.atomic
def lock_session(user, session_id, revision, participants, second_signoff):
    session = QASession.objects.select_for_update().select_related('machine').get(pk=session_id)
    require_editor(user, session)
    if session.revision != revision: raise ValidationError('Session changed. Reload and review before locking.')
    sections = session.snapshot['sections']
    # During the first slice, unimplemented sections cannot become completed clinical QA.
    if any(not s.get('implemented') for s in sections):
        raise ValidationError('Full QA locking is unavailable until all required worksheet pages are implemented and reviewed.')
    entries = {e.key: e for e in session.entries.all()}
    if any(s['key'] not in entries or not entries[s['key']].complete for s in sections):
        raise ValidationError('Complete every required section before locking.')
    session.participants = participants
    session.second_signoff = second_signoff
    session.state = 'locked'
    session.locked_at = timezone.now()
    session.revision += 1
    session.save()
    payload = {'snapshot': session.snapshot, 'participants': participants, 'second_signoff': second_signoff,
        'entries': [{'key': e.key, 'data': e.data, 'complete': e.complete, 'measured_at': str(e.measured_at),'instruments':e.instruments,'instrument_qa_date':str(e.instrument_date)} for e in entries.values()]}
    LockedRevision.objects.create(session=session, revision=session.revision, payload=payload, actor=user)
    audit(user, 'session.locked', f'session:{session.pk}', after={'revision': session.revision})

@transaction.atomic
def unlock_session(user, session_id, reason):
    if not user.is_superuser: raise PermissionDenied('Only an administrator may reopen records.')
    if not reason.strip(): raise ValidationError('A correction reason is required.')
    session = QASession.objects.select_for_update().get(pk=session_id)
    if session.state != 'locked': raise ValidationError('Only locked records can be reopened.')
    session.state = 'reopened'
    session.revision += 1
    session.save()
    audit(user, 'session.reopened', f'session:{session.pk}', before={'state': 'locked'}, after={'state': 'reopened'}, reason=reason)
