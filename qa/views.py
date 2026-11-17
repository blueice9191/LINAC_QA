from copy import deepcopy
from datetime import date
import json
import uuid
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST
from .models import Machine, BaselineVersion, QASession, Instrument, CalibrationVersion, AuditEvent, GoldenTemplate, Site
from .forms import NewSessionForm, InstrumentForm, AccountForm
from .calculations import output_result, number
from .services import require_machine, require_site, require_editor, start_session, save_section, change_baseline, lock_session, unlock_session, audit

def machines_for(user):
    return Machine.objects.all() if user.is_superuser else user.qa_machines.all()

def session_for(user, pk):
    s = get_object_or_404(QASession.objects.select_related('machine__site','editor','baseline'), pk=pk)
    require_machine(user, s.machine)
    return s

def show_error(request, error):
    messages.error(request, '; '.join(error.messages) if isinstance(error, ValidationError) else str(error))

@login_required
def dashboard(request):
    machines = machines_for(request.user).select_related('site')
    sessions = QASession.objects.filter(machine__in=machines).select_related('machine','editor').order_by('-updated_at')[:15]
    return render(request, 'qa/dashboard.html', {'machines': machines, 'sessions': sessions})

@login_required
def new_session(request, machine_id):
    machine = get_object_or_404(Machine.objects.select_related('site'), pk=machine_id)
    require_machine(request.user, machine)
    form = NewSessionForm(request.POST or None, site=machine.site, initial={'period':date.today()})
    if request.method == 'POST' and form.is_valid():
        frequency = form.cleaned_data['frequency']
        baseline = machine.baselines.filter(template__frequency=frequency).order_by('-created_at','-pk').first()
        if not baseline:
            form.add_error(None, 'Create a machine baseline from a golden template first.')
        else:
            instruments = []
            for key in ['chamber','electrometer']:
                cal = form.cleaned_data[key]
                instruments.append({'kind': key, 'name': cal.instrument.name, 'serial': cal.instrument.serial,
                    'calibration_id': cal.pk, 'date': str(cal.date), 'coefficients': cal.coefficients})
            period = form.cleaned_data['period'].replace(day=1)
            if frequency == 'annual': period = period.replace(month=1)
            s = start_session(request.user, baseline, period, instruments)
            messages.success(request, 'QA session created. Its starting baseline and instrument calibrations are preserved.')
            return redirect('session', pk=s.pk)
    return render(request, 'qa/form.html', {'form':form, 'title':'New QA session', 'subtitle':str(machine), 'button':'Create session'})

def section_rows(s, data):
    rows = []
    for energy in s.snapshot.get('energies', []):
        if not energy.get('active'): continue
        readings = [data.get(energy['id'] + '_' + str(i), '') for i in range(3)]
        try: result = output_result(energy, readings, data.get('temperature'), data.get('pressure'), s.snapshot.get('output', {}))
        except ValueError as e: result = {'status': 'Invalid', 'detail': str(e)}
        saved = data.get('_computed', {})
        if isinstance(saved,dict) and energy['id'] in saved.get('results',{}):
            result = saved['results'][energy['id']]
        rows.append({'energy':energy, 'fields': [{'name':energy['id']+'_'+str(i), 'value':v} for i,v in enumerate(readings)], 'result':result})
    return rows

@login_required
def session_view(request, pk, key=None):
    s = session_for(request.user, pk)
    sections = s.snapshot.get('sections', [])
    key = key or sections[0]['key']
    section = next((x for x in sections if x['key'] == key), None)
    if not section: raise Http404()
    entry = s.entries.filter(key=key).first()
    data = deepcopy(entry.data) if entry else {}
    can_edit = s.editor_id == request.user.pk and s.state != 'locked'
    error = None
    if request.method == 'POST':
        require_editor(request.user, s)
        if not section.get('implemented'): raise PermissionDenied('This worksheet is not yet implemented.')
        data = {k:v for k,v in request.POST.items() if k not in ['csrfmiddlewaretoken','revision','complete','measured_at']}
        try:
            measured = parse_datetime(request.POST.get('measured_at',''))
            if not measured: raise ValidationError('A measurement date and time is required.')
            if timezone.is_naive(measured): measured = timezone.make_aware(measured)
            complete = request.POST.get('complete') == 'on'
            if key == 'output':
                for field in ['temperature','pressure']:
                    number(data.get(field))
                rows = section_rows(s, data)
                if any(r['result']['status']=='Invalid' for r in rows): raise ValidationError('Correct invalid output inputs before saving.')
                if complete and any(r['result']['status']=='Incomplete' for r in rows): raise ValidationError('Measure every active energy before marking this section complete.')
            if key == 'safety' and complete and any(data.get(k) not in ['Pass','Fail'] for k in ['lights','intercom','video','door']):
                raise ValidationError('Record all four safety results.')
            save_section(request.user, s.pk, int(request.POST.get('revision',0)), key, data, complete, measured)
            messages.success(request, 'Section saved.')
            return redirect('section', pk=s.pk, key=key)
        except (ValidationError,ValueError) as exc:
            error = '; '.join(exc.messages) if isinstance(exc,ValidationError) else str(exc)
    entries = {e.key:e for e in s.entries.all()}
    nav = [dict(x, done=bool(entries.get(x['key']) and entries[x['key']].complete)) for x in sections]
    safety = [{'key':k,'label':n,'value':data.get(k,'')} for k,n in [('lights','Warning lights'),('intercom','Intercom'),('video','Video monitor'),('door','Door interlock')]]
    measured_at = request.POST.get('measured_at') if request.method == 'POST' else (timezone.localtime(entry.measured_at).strftime('%Y-%m-%dT%H:%M') if entry and entry.measured_at else timezone.localtime().strftime('%Y-%m-%dT%H:%M'))
    return render(request, 'qa/session.html', {'session':s,'section':section,'nav':nav,'data':data,'entry':entry,'can_edit':can_edit,
        'rows':section_rows(s,data) if key=='output' else [],'safety':safety,'error':error,'measured_at':measured_at,
        'completed':sum(x['done'] for x in nav),'total':len(nav)})

@login_required
@require_POST
def review(request, pk):
    s = session_for(request.user, pk)
    try:
        if request.POST.get('action') == 'unlock': unlock_session(request.user, pk, request.POST.get('reason',''))
        else: lock_session(request.user, pk, int(request.POST.get('revision',0)), s.participants, s.second_signoff)
        messages.success(request, 'Review state updated.')
    except (ValidationError,ValueError) as e: show_error(request,e)
    return redirect('session',pk=pk)

@login_required
def report(request, pk):
    s = session_for(request.user, pk)
    entries = {e.key:e for e in s.entries.all()}
    groups = []
    for section in s.snapshot['sections']:
        entry = entries.get(section['key'])
        labels = {'lights':'Warning lights','intercom':'Intercom','video':'Video monitor','door':'Door interlock','comments':'Comments'}
        fields = [{'label':labels.get(k,k.replace('_',' ').capitalize()),'value':v} for k,v in (entry.data.items() if entry else [])
            if not k.startswith('_') and k not in ['participants','second_signoff']]
        groups.append({'section':section,'entry':entry, 'rows':section_rows(s,entry.data if entry else {}) if section['key']=='output' else []})
        groups[-1]['fields'] = fields
    events = AuditEvent.objects.filter(target__startswith=f'session:{pk}/') | AuditEvent.objects.filter(target=f'session:{pk}')
    return render(request, 'qa/report.html', {'session':s,'groups':groups,'events':events.order_by('-created_at')[:50]})

def parse_config(post, original):
    config = deepcopy(original)
    names = set()
    for e in config.get('energies', []):
        prefix = e['id']
        e['name'] = post.get(prefix+'_name', e['name']).strip()
        if not e['name'] or e['name'].casefold() in names: raise ValidationError('Energy names must be nonempty and unique.')
        names.add(e['name'].casefold())
        e['active'] = post.get(prefix+'_active') == 'on'
        for field in ['raw','tg51']:
            value = post.get(prefix+'_'+field, e.get(field,''))
            if number(value) is None or number(value) <= 0: raise ValidationError('Reference readings and TG-51 outputs must be positive.')
            e[field] = value
        e['depth'] = post.get(prefix+'_depth',e.get('depth','')).strip()
    new_name = post.get('new_name','').strip()
    if new_name:
        if new_name.casefold() in names: raise ValidationError('Energy name already exists.')
        raw,tg51 = post.get('new_raw',''),post.get('new_tg51','')
        if not number(raw) or number(raw)<=0 or not number(tg51) or number(tg51)<=0: raise ValidationError('New energies need positive baseline readings and TG-51 output.')
        config['energies'].append({'id':str(uuid.uuid4()),'name':new_name,'active':True,'raw':raw,'tg51':tg51,'depth':post.get('new_depth','')})
    for field in ['temperature','pressure']:
        value = post.get(field,config['output'][field])
        if number(value) is None: raise ValidationError('Enter baseline temperature and pressure.')
        config['output'][field] = value
    if number(config['output']['pressure']) <= 0 or number(config['output']['temperature']) <= number('-273.2'):
        raise ValidationError('Check baseline temperature and positive pressure.')
    if not any(e['active'] for e in config['energies']): raise ValidationError('At least one energy must remain active.')
    return config

@login_required
def baseline(request, machine_id, frequency='monthly'):
    machine = get_object_or_404(Machine,pk=machine_id)
    require_machine(request.user,machine)
    if frequency not in ['monthly','annual']: raise Http404()
    b = machine.baselines.filter(template__frequency=frequency).order_by('-created_at','-pk').first()
    if not b: raise Http404('No baseline is configured.')
    if request.method == 'POST':
        try:
            submitted = get_object_or_404(BaselineVersion,pk=request.POST.get('baseline_id'),machine=machine,template__frequency=frequency)
            config = parse_config(request.POST, submitted.config)
            change_baseline(request.user, submitted, config, request.POST.get('reason',''))
            messages.success(request,'New baseline version saved. Existing sessions retain their original configuration.')
            return redirect('baseline', machine_id=machine_id, frequency=frequency)
        except (ValueError,ValidationError) as e: show_error(request,e)
    latest_templates = {}
    for t in GoldenTemplate.objects.filter(frequency=frequency).order_by('-version'):
        latest_templates.setdefault(t.name,t)
    return render(request,'qa/baseline.html',{'machine':machine,'baseline':b,'config':b.config,'frequency':frequency,'golden_templates':latest_templates.values()})

@login_required
def instruments(request, site_id, instrument_id=None):
    site = get_object_or_404(Site,pk=site_id)
    require_site(request.user,site)
    instrument = get_object_or_404(Instrument,pk=instrument_id,site=site) if instrument_id else None
    latest = instrument.calibrations.order_by('-created_at','-pk').first() if instrument else None
    initial = {'kind':instrument.kind,'name':instrument.name,'serial':instrument.serial,'date':latest.date,'coefficients':latest.coefficients} if latest else {}
    form = InstrumentForm(request.POST or None, initial=initial)
    if request.method=='POST' and form.is_valid():
        with transaction.atomic():
            d = form.cleaned_data
            if instrument:
                instrument = Instrument.objects.select_for_update().get(pk=instrument.pk)
                before = {'name':instrument.name,'serial':instrument.serial,'kind':instrument.kind}
                instrument.name,instrument.serial,instrument.kind = d['name'],d['serial'],d['kind']
                instrument.save()
            else:
                before={}
                instrument=Instrument.objects.create(site=site,name=d['name'],serial=d['serial'],kind=d['kind'])
            c = CalibrationVersion.objects.create(instrument=instrument,date=d['date'],coefficients=d['coefficients'],reason=d['reason'],created_by=request.user)
            audit(request.user,'instrument.calibrated',f'instrument:{instrument.pk}',before,{'calibration':c.pk,'name':instrument.name,'serial':instrument.serial,'coefficients':c.coefficients,'date':str(c.date)},d['reason'])
        messages.success(request,'Instrument calibration version saved.')
        return redirect('instruments',site_id=site.pk)
    return render(request,'qa/instruments.html',{'site':site,'form':form,'instruments':Instrument.objects.filter(site=site).prefetch_related('calibrations'),'editing':instrument})

@login_required
def accounts(request):
    if not request.user.is_superuser: raise PermissionDenied()
    U = get_user_model()
    form = AccountForm(request.POST if request.POST.get('action')=='create' else None)
    if request.method=='POST':
        try:
            with transaction.atomic():
                action=request.POST.get('action')
                if action=='create' and form.is_valid():
                    d=form.cleaned_data
                    u=U.objects.create_user(d['username'],password=d['password'],first_name=d['name'],is_superuser=d['administrator'],is_staff=d['administrator'])
                    audit(request.user,'account.created',f'user:{u.pk}',after={'username':u.username,'administrator':u.is_superuser})
                    messages.success(request,'Account created. Assign its site and machines below.')
                    return redirect('accounts')
                if action in ['reset','assign','deactivate']:
                    u=get_object_or_404(U,pk=request.POST.get('user_id'))
                    if action=='reset':
                        pw=request.POST.get('password','')
                        validate_password(pw,u)
                        u.set_password(pw); u.save()
                        audit(request.user,'account.password_reset',f'user:{u.pk}')
                    elif action=='deactivate':
                        if u.pk==request.user.pk: raise ValidationError('You cannot deactivate your current administrator account.')
                        u.is_active=False; u.save()
                        audit(request.user,'account.deactivated',f'user:{u.pk}')
                    else:
                        machine_ids=list(Machine.objects.filter(pk__in=request.POST.getlist('machines')).values_list('pk',flat=True))
                        site_ids=list(Site.objects.filter(pk__in=request.POST.getlist('sites')).values_list('pk',flat=True))
                        before={'machines':list(u.qa_machines.values_list('pk',flat=True)), 'sites':list(u.qa_sites.values_list('pk',flat=True))}
                        u.qa_machines.set(machine_ids); u.qa_sites.set(site_ids)
                        audit(request.user,'account.assigned',f'user:{u.pk}',before,{'machines':machine_ids,'sites':site_ids})
                    messages.success(request,'Account updated.'); return redirect('accounts')
        except ValidationError as e: show_error(request,e)
    users=[]
    for u in U.objects.all().order_by('username'):
        users.append({'user':u,'machines':[{'object':m,'assigned':u.qa_machines.filter(pk=m.pk).exists()} for m in Machine.objects.all()],
            'sites':[{'object':s,'assigned':u.qa_sites.filter(pk=s.pk).exists()} for s in Site.objects.all()]})
    return render(request,'qa/accounts.html',{'form':form,'users':users})

@login_required
def templates(request):
    if not request.user.is_superuser: raise PermissionDenied()
    groups={}
    for t in GoldenTemplate.objects.order_by('name','-version'):
        groups.setdefault(t.name,t)
    if request.method=='POST':
        original=get_object_or_404(GoldenTemplate,pk=request.POST.get('template_id'))
        try:
            with transaction.atomic():
                GoldenTemplate.objects.select_for_update().get(pk=original.pk)
                latest=GoldenTemplate.objects.filter(name=original.name,frequency=original.frequency).order_by('-version').first()
                if latest.pk!=original.pk: raise ValidationError('Template changed. Reload before editing.')
                reason=request.POST.get('reason','').strip()
                if not reason: raise ValidationError('A change reason is required.')
                config=parse_config(request.POST,original.config)
                new=GoldenTemplate.objects.create(name=original.name,frequency=original.frequency,version=latest.version+1,config=config)
                audit(request.user,'template.versioned',f'template:{new.pk}',original.config,config,reason)
            messages.success(request,'Golden template version saved. Existing machine baselines remain unchanged.')
            return redirect('templates')
        except (ValidationError,ValueError) as e: show_error(request,e)
    return render(request,'qa/templates.html',{'templates':groups.values()})

@login_required
@require_POST
def copy_template(request,machine_id):
    machine=get_object_or_404(Machine,pk=machine_id)
    require_machine(request.user,machine)
    template=get_object_or_404(GoldenTemplate,pk=request.POST.get('template_id'))
    with transaction.atomic():
        Machine.objects.select_for_update().get(pk=machine.pk)
        existing=machine.baselines.filter(template=template).order_by('-version').first()
        b=BaselineVersion.objects.create(machine=machine,template=template,version=(existing.version+1 if existing else 1),config=deepcopy(template.config),reason='Copied golden template',created_by=request.user)
        audit(request.user,'baseline.copied',f'machine:{machine.pk}',after={'baseline':b.pk,'template':template.pk})
    messages.success(request,'Golden template copied into a new machine baseline.')
    return redirect('baseline',machine_id=machine.pk,frequency=template.frequency)
