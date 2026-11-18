from urllib.parse import urlencode
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from .models import Site, Instrument
from .instrument_forms import InstrumentForm, InstrumentDeleteForm, WorksheetInstrumentForm, calibration_initial
from .instrument_services import factor_options, calibration_status, save_instrument, retire_instrument, worksheet_date, select_worksheet_instruments

def inventory_url(site_id=None,**parameters):
    if site_id is not None: parameters={'site':site_id}|parameters
    return reverse('instrument_catalog')+('?' + urlencode(parameters) if parameters else '')

@login_required
def catalog(request,site_id=None,instrument_id=None):
    sites=list((Site.objects.all() if request.user.is_superuser else request.user.qa_sites.all()).filter(is_deleted=False).order_by('name','pk'))
    raw=site_id if site_id is not None else request.GET.get('site')
    try: requested=int(raw) if raw is not None else None
    except (TypeError,ValueError): raise Http404('Invalid site.')
    site=next((s for s in sites if s.pk==requested),None)
    if requested is not None and site is None: raise PermissionDenied('This site is not assigned to you.')
    site=site or (sites[0] if sites else None)
    action='edit' if instrument_id is not None else request.GET.get('action')
    raw_id=instrument_id if instrument_id is not None else request.GET.get('instrument')
    instrument=None;form=None;cal=None
    if raw_id is not None:
        try: raw_id=int(raw_id)
        except (TypeError,ValueError): raise Http404('Invalid instrument.')
        if not site: raise PermissionDenied('No site assigned.')
        instrument=get_object_or_404(Instrument,pk=raw_id,site=site,active=True)
        cal=instrument.calibrations.order_by('-created_at','-pk').first()
    if request.method=='POST' and not action: raise Http404('Select an instrument action.')
    if action:
        if not site: raise PermissionDenied('No site assigned.')
        if action not in {'add','edit','delete'}: raise Http404('Unknown instrument action.')
        if action in {'edit','delete'} and not instrument: raise Http404('Select an instrument.')
        data=request.POST if request.method=='POST' else None
        if action=='delete': form=InstrumentDeleteForm(data,initial={'revision':instrument.revision})
        else:
            initial=calibration_initial(instrument,cal) if instrument else {'kind':request.GET.get('kind','chamber')}
            if initial.get('kind') not in {'chamber','electrometer'}: raise Http404('Unknown instrument category.')
            form=InstrumentForm(data,initial=initial)
            if instrument: form.fields['kind'].disabled=True
        if request.method=='POST' and form.is_valid():
            try:
                if action=='delete': retire_instrument(request.user,site,instrument.pk,form.cleaned_data['revision'],form.cleaned_data['reason'])
                else: save_instrument(request.user,site,form.cleaned_data,instrument.pk if instrument else None)
                messages.success(request,'Instrument removed from active inventory. Historical QA is preserved.' if action=='delete' else 'Instrument and calibration version saved.')
                return redirect(inventory_url(site.pk))
            except ValidationError as exc: form.add_error(None,exc)
            except Instrument.DoesNotExist: form.add_error(None,'This instrument is no longer active. Reload the inventory.')
    rows=[]
    if site:
        for item in Instrument.objects.filter(site=site,active=True).prefetch_related('calibrations').order_by('name','pk'):
            latest=max(item.calibrations.all(),key=lambda c:(c.created_at,c.pk),default=None)
            rows.append({'instrument':item,'calibration':latest,'factors':factor_options(latest) if latest else [],
                'status':calibration_status(latest.due_date if latest else None,timezone.localdate()),
                'edit_url':inventory_url(site.pk,action='edit',instrument=item.pk),
                'delete_url':inventory_url(site.pk,action='delete',instrument=item.pk)})
    return render(request,'qa/instruments.html',{'sites':sites,'site':site,'rows':rows,'form':form,'editing':instrument,'calibration':cal,'action':action,
        'chambers':[r for r in rows if r['instrument'].kind=='chamber'],'electrometers':[r for r in rows if r['instrument'].kind=='electrometer'],
        'cancel_url':inventory_url(site.pk if site else None),'add_chamber_url':inventory_url(site.pk,action='add',kind='chamber') if site else None,
        'add_electrometer_url':inventory_url(site.pk,action='add',kind='electrometer') if site else None,
        'history':[{'calibration':c,'factors':factor_options(c)} for c in instrument.calibrations.order_by('-created_at','-pk')] if instrument else []})

@login_required
def worksheet_picker(request,pk,key):
    from .views import session_for
    from .services import require_editor,require_site
    session=session_for(request.user,pk)
    require_site(request.user,session.machine.site)
    try: require_editor(request.user,session)
    except ValidationError as exc:
        messages.error(request,'; '.join(exc.messages));return redirect('section',pk=pk,key=key)
    section=next((s for s in session.snapshot['sections'] if s['key']==key),None)
    if not section: raise Http404('Unknown worksheet.')
    entry=session.entries.filter(key=key).first()
    items=entry.instruments if entry and entry.instruments else session.snapshot.get('instruments',[])
    initial={'qa_date':worksheet_date(session,entry),'revision':session.revision}
    for item in items:
        initial[item['kind']]=item.get('calibration_id')
        if item['kind']=='electrometer' and item.get('selected_range'):
            initial['electrometer_range']=f'{item["calibration_id"]}:{item["selected_range"]["key"]}'
    form=WorksheetInstrumentForm(request.POST if request.method=='POST' else None,site=session.machine.site,initial=initial)
    if request.method=='POST' and form.is_valid():
        try:
            select_worksheet_instruments(request.user,pk,form.cleaned_data['revision'],key,form.snapshots(),form.cleaned_data['qa_date'],form.cleaned_data['reset_measurements'])
            messages.success(request,'Worksheet instrument selection saved. Other worksheets were not changed.')
            return redirect('section',pk=pk,key=key)
        except ValidationError as exc: form.add_error(None,exc)
    return render(request,'qa/instrument_selection.html',{'form':form,'session':session,'section':section,'selection_metadata':form.selection_metadata})
