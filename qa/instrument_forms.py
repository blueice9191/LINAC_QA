from datetime import date
from decimal import Decimal
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Instrument, CalibrationVersion
from .instrument_services import RANGE_SLOTS, factor_options, selectable, calibration_status, calibration_snapshot

def positive_factor(**kwargs):
    return forms.DecimalField(max_digits=36,decimal_places=18,min_value=Decimal('0.000000000000000001'),required=False,**kwargs)

class InstrumentForm(forms.Form):
    kind=forms.ChoiceField(choices=Instrument._meta.get_field('kind').choices,label='Category')
    name=forms.CharField(max_length=160,label='Instrument name / model')
    serial=forms.CharField(max_length=100,label='Serial number')
    date=forms.DateField(label='Calibration date',widget=forms.DateInput(attrs={'type':'date'}))
    due_date=forms.DateField(label='Due recalibration date',widget=forms.DateInput(attrs={'type':'date'}))
    chamber_factor=positive_factor(label='P_elec (nC/reading)')
    chamber_unit=forms.CharField(required=False,label='P_elec units',initial='nC/reading',disabled=True,widget=forms.TextInput(attrs={'readonly':True}))
    chamber_radius=forms.DecimalField(max_digits=18,decimal_places=9,min_value=Decimal('0'),required=False,label='r_cav (cm)',help_text='Enter 0 for a parallel-plate chamber where applicable.')
    reason=forms.CharField(label='Reason / calibration reference',widget=forms.Textarea(attrs={'rows':2}))
    revision=forms.IntegerField(min_value=1,required=False,widget=forms.HiddenInput)
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for key,mode,label in RANGE_SLOTS:
            self.fields[key+'_label']=forms.CharField(max_length=100,required=False,label=label+' label')
            self.fields[key+'_factor']=positive_factor(label=label+' factor')
            self.fields[key+'_unit']=forms.CharField(max_length=60,required=False,initial='dimensionless',label=label+' factor units')
        kind=self.data.get('kind',self.initial.get('kind','chamber')) if self.is_bound else self.initial.get('kind','chamber')
        for field in ['chamber_factor','chamber_radius']:
            self.fields[field].disabled=(kind=='electrometer')
        for key,_,_ in RANGE_SLOTS:
            for suffix in ['label','factor','unit']: self.fields[key+'_'+suffix].disabled=(kind=='chamber')
    @property
    def range_groups(self):
        return [{'key':key,'mode':mode,'title':title,'label':self[key+'_label'],'factor':self[key+'_factor'],'unit':self[key+'_unit']} for key,mode,title in RANGE_SLOTS]
    def clean(self):
        d=super().clean()
        if d.get('date') and d.get('due_date') and d['due_date']<d['date']: self.add_error('due_date','The due date cannot precede the calibration date.')
        if d.get('kind')=='chamber':
            if not d.get('chamber_factor'): self.add_error('chamber_factor','Enter a positive P_elec value in nC/reading.')
            if d.get('chamber_radius') is None: self.add_error('chamber_radius','Enter r_cav in cm; zero is allowed.')
            d['coefficients']={'schema':3,'chamber':{'parameter':'P_elec','factor':str(d.get('chamber_factor','')),'unit':'nC/reading','r_cav':str(d.get('chamber_radius','')),'r_cav_unit':'cm'}}
        else:
            ranges=[];labels=set()
            for key,mode,title in RANGE_SLOTS:
                label,factor,unit=d.get(key+'_label',''),d.get(key+'_factor'),d.get(key+'_unit','')
                if label or factor is not None:
                    if not label: self.add_error(key+'_label','Enter a range label.')
                    if factor is None: self.add_error(key+'_factor','Enter a positive calibration factor.')
                    if not unit: self.add_error(key+'_unit','Enter the factor units.')
                    if (mode,label.casefold()) in labels: self.add_error(key+'_label','Use a distinct label for each range in this mode.')
                    labels.add((mode,label.casefold()))
                    if label and factor is not None and unit: ranges.append({'key':key,'mode':mode,'label':label,'factor':str(factor),'unit':unit})
            if not ranges: self.add_error(None,'Configure at least one electrometer charge or current range.')
            d['coefficients']={'schema':2,'ranges':ranges}
        return d

class InstrumentDeleteForm(forms.Form):
    confirm=forms.BooleanField(label='Remove this instrument from active inventory; keep its history.')
    revision=forms.IntegerField(min_value=1,widget=forms.HiddenInput)
    reason=forms.CharField(widget=forms.Textarea(attrs={'rows':2}))

def calibration_initial(instrument,cal):
    initial={'kind':instrument.kind,'name':instrument.name,'serial':instrument.serial,'revision':instrument.revision}
    if cal:
        initial.update(date=cal.date,due_date=cal.due_date)
        for option in factor_options(cal):
            if instrument.kind=='chamber':
                # Do not silently reinterpret an old factor with different units.
                if option['unit']=='nC/reading': initial['chamber_factor']=option['factor']
                initial['chamber_radius']=option.get('r_cav')
            else:
                for field in ['label','factor','unit']: initial[option['key']+'_'+field]=option[field]
    return initial

class InstrumentSelectionForm(forms.Form):
    chamber=forms.ModelChoiceField(queryset=CalibrationVersion.objects.none(),label='Ion chamber')
    electrometer=forms.ModelChoiceField(queryset=CalibrationVersion.objects.none(),label='Electrometer')
    electrometer_range=forms.ChoiceField(choices=[],label='Electrometer range and calibration factor')
    def __init__(self,*args,site,**kwargs):
        super().__init__(*args,**kwargs)
        instruments=Instrument.objects.filter(site=site,active=True).prefetch_related('calibrations').order_by('name','pk')
        latest=[]
        for instrument in instruments:
            cal=max(instrument.calibrations.all(),key=lambda c:(c.created_at,c.pk),default=None)
            if cal and selectable(cal): latest.append(cal)
        self.selection_metadata={}
        choices=[('','Choose an electrometer range')]
        for cal in latest:
            self.selection_metadata[str(cal.pk)]={'due_date':str(cal.due_date),'name':cal.instrument.name}
            if cal.instrument.kind=='electrometer':
                for r in factor_options(cal): choices.append((f'{cal.pk}:{r["key"]}',f'{cal.instrument.name} — {r["mode"].title()}: {r["label"]} · {r["factor"]} {r["unit"]}'))
        self.fields['electrometer_range'].choices=choices
        for kind in ['chamber','electrometer']:
            self.fields[kind].queryset=CalibrationVersion.objects.filter(pk__in=[c.pk for c in latest if c.instrument.kind==kind]).select_related('instrument')
            self.fields[kind].label_from_instance=lambda c: f'{c.instrument.name} · {c.instrument.serial} · calibrated {c.date} · due {c.due_date}'
            self.fields[kind].widget.attrs['data-instrument-choice']=kind
        self.fields['electrometer_range'].widget.attrs['data-electrometer-range']=''
    def clean(self):
        d=super().clean()
        cal=d.get('electrometer');choice=d.get('electrometer_range','')
        if cal and choice and not choice.startswith(str(cal.pk)+':'): self.add_error('electrometer_range','Choose a range belonging to the selected electrometer.')
        return d
    def snapshots(self):
        d=self.cleaned_data
        key=d['electrometer_range'].split(':',1)[1]
        return [calibration_snapshot(d['chamber']),calibration_snapshot(d['electrometer'],key)]

class WorksheetInstrumentForm(InstrumentSelectionForm):
    qa_date=forms.DateField(label='QA date for this worksheet',widget=forms.DateInput(attrs={'type':'date','data-qa-date':''}))
    revision=forms.IntegerField(min_value=1,widget=forms.HiddenInput)
    reset_measurements=forms.BooleanField(required=False,label='Reset saved measurements, results and completion on this worksheet if the instrument selection changes.')
