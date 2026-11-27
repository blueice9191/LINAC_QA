from copy import deepcopy
from datetime import date
import json
import uuid
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST
from .models import Machine, BaselineVersion, QASession, AuditEvent, GoldenTemplate, Site
from .forms import NewSessionForm
from .calculations import output_result, number
from .services import require_machine, require_site, require_editor, start_session, save_section, change_baseline, lock_session, unlock_session, audit
from .legacy_snapshots import snapshot_display,worksheet_date

def machines_for(user):
    return (Machine.objects.all() if user.is_superuser else user.qa_machines.all()).filter(is_deleted=False,site__is_deleted=False)

def session_for(user, pk):
    s = get_object_or_404(QASession.objects.select_related('machine__site','editor','baseline'), pk=pk)
    require_machine(user, s.machine)
    return s

def show_error(request, error):
    messages.error(request, '; '.join(error.messages) if isinstance(error, ValidationError) else str(error))

@login_required
def dashboard(request):
    from .workbook_services import permitted_machines
    from .models import WorkbookQARecord,Site,QABook
    machines=permitted_machines(request.user)
    try:
        machine_id=int(request.GET['linac']) if request.GET.get('linac') else None
        take=max(12,int(request.GET.get('take','12')))
        selected_year=int(request.GET['year']) if request.GET.get('year') else None
        book_id=int(request.GET['book']) if request.GET.get('book') else None
        if selected_year is not None and not 1<=selected_year<=9999:raise ValueError()
    except ValueError:raise Http404('Invalid selection.')
    if machine_id is None and not request.user.is_superuser:
        first=machines.first();machine_id=first.pk if first else None
    if machine_id and not machines.filter(pk=machine_id).exists():raise PermissionDenied('This linac is not assigned to you.')
    runs=WorkbookQARecord.objects.filter(machine__in=machines).select_related('machine__site','editor').order_by('-run_date','-created_at','-pk')
    if machine_id:runs=runs.filter(machine_id=machine_id)
    elif request.user.is_superuser:runs=runs.none()
    from django.db.models import Count,Q
    books=QABook.objects.filter(machine_id=machine_id).annotate(total=Count('runs'),foreign_runs=Count('runs',filter=~Q(runs__editor=request.user))).order_by('-created_at','-pk') if machine_id else QABook.objects.none()
    if (selected_year is not None or book_id is not None) and not machine_id:raise Http404('Choose a linac before a book.')
    books=list(books)
    for book in books:
        book.can_edit=request.user.is_superuser or book.created_by_id==request.user.pk
        book.can_delete=book.can_edit and (request.user.is_superuser or not book.foreign_runs)
    selected_book=None
    if book_id is not None:
        selected_book=next((b for b in books if b.pk==book_id),None)
        if not selected_book:raise Http404('Book unavailable for this linac.')
    elif selected_year:selected_book=next((b for b in books if b.label==str(selected_year)),None)
    if selected_book:runs=runs.filter(book=selected_book)
    take=min(take,max(12,runs.count()))
    rows=list(runs[:take+1]);more=len(rows)>take
    for run in rows:
        run.season={12:'winter',1:'winter',2:'winter',3:'spring',4:'spring',5:'spring',6:'summer',7:'summer',8:'summer',9:'autumn',10:'autumn',11:'autumn'}[run.period.month]
    sites=[]
    if request.user.is_superuser:
        by_site={}
        for linac in machines:by_site.setdefault(linac.site_id,[]).append(linac)
        for site in Site.objects.filter(is_deleted=False).order_by('name','pk'):
            site_linacs=by_site.get(site.pk,[])
            sites.append({'site':site,'linacs':site_linacs,'selected':machine_id in [m.pk for m in site_linacs]})
    return render(request,'qa/workbook_qa_dashboard.html',{'machines':machines,'runs':rows[:take],
        'selected_year':selected_year,'books':books,'selected_book':selected_book,'selected_book_id':selected_book.pk if selected_book else None,'selected_linac':machines.filter(pk=machine_id).first() if machine_id else None,'selected_machine':machine_id,'admin_tree':sites,'has_more':more,'next_take':take+12,'take':take})

@login_required
def new_session(request, machine_id):
    machine = get_object_or_404(Machine.objects.select_related('site'), pk=machine_id)
    require_machine(request.user, machine)
    if machine.is_deleted or machine.site.is_deleted: raise PermissionDenied('This linac is no longer active.')
    require_site(request.user,machine.site)
    form = NewSessionForm(request.POST if request.method=='POST' else None, initial={'period':timezone.localdate(),'qa_date':timezone.localdate()})
    if request.method == 'POST' and form.is_valid():
        frequency = form.cleaned_data['frequency']
        baseline = machine.baselines.filter(template__frequency=frequency).order_by('-created_at','-pk').first()
        if not baseline:
            form.add_error(None, 'Create a machine baseline from a golden template first.')
        else:
            period = form.cleaned_data['period'].replace(day=1)
            if frequency == 'annual': period = period.replace(month=1)
            try:
                s = start_session(request.user, baseline, period, [],form.cleaned_data['qa_date'])
                messages.success(request, 'QA session created.')
                return redirect('session', pk=s.pk)
            except ValidationError as exc: form.add_error(None,exc)
    return render(request, 'qa/new_session.html', {'form':form,'machine':machine})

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
    can_edit = s.editor_id == request.user.pk and s.state != 'locked' and not s.machine.is_deleted and not s.machine.site.is_deleted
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
    default_measurement = str(worksheet_date(s,entry)) + timezone.localtime().strftime('T%H:%M')
    measured_at = request.POST.get('measured_at') if request.method == 'POST' else (timezone.localtime(entry.measured_at).strftime('%Y-%m-%dT%H:%M') if entry and entry.measured_at else default_measurement)
    return render(request, 'qa/session.html', {'session':s,'section':section,'nav':nav,'data':data,'entry':entry,'can_edit':can_edit,
        'rows':section_rows(s,data) if key=='output' else [],'safety':safety,'error':error,'measured_at':measured_at,
        'completed':sum(x['done'] for x in nav),'total':len(nav),
        'worksheet_instruments':snapshot_display(entry.instruments if entry and entry.instruments else s.snapshot.get('instruments',[]),worksheet_date(s,entry)),
        'instrument_date':worksheet_date(s,entry)})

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
        groups[-1]['instruments']=snapshot_display(entry.instruments,worksheet_date(s,entry)) if entry and entry.instruments else []
        groups[-1]['instrument_date']=worksheet_date(s,entry)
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
    if not b:
        if machine.is_deleted or machine.site.is_deleted: raise PermissionDenied('This linac is no longer active.')
        latest={}
        for t in GoldenTemplate.objects.filter(frequency=frequency).order_by('-version'):
            latest.setdefault(t.name,t)
        return render(request,'qa/baseline_setup.html',{'machine':machine,'frequency':frequency,'golden_templates':latest.values()})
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
@require_POST
def copy_template(request,machine_id):
    machine=get_object_or_404(Machine,pk=machine_id)
    require_machine(request.user,machine)
    if machine.is_deleted or machine.site.is_deleted: raise PermissionDenied('This linac is no longer active.')
    template=get_object_or_404(GoldenTemplate,pk=request.POST.get('template_id'))
    with transaction.atomic():
        Machine.objects.select_for_update().get(pk=machine.pk)
        existing=machine.baselines.filter(template=template).order_by('-version').first()
        b=BaselineVersion.objects.create(machine=machine,template=template,version=(existing.version+1 if existing else 1),config=deepcopy(template.config),reason='Copied golden template',created_by=request.user)
        audit(request.user,'baseline.copied',f'machine:{machine.pk}',after={'baseline':b.pk,'template':template.pk})
    messages.success(request,'Golden template copied into a new machine baseline.')
    return redirect('baseline',machine_id=machine.pk,frequency=template.frequency)
