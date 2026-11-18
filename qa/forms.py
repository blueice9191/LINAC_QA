from django import forms
from .models import Instrument, CalibrationVersion

class NewSessionForm(forms.Form):
    frequency = forms.ChoiceField(choices=[('monthly','Monthly QA'),('annual','Annual QA')])
    period = forms.DateField(label='Reporting period', widget=forms.DateInput(attrs={'type':'date'}))
    chamber = forms.ModelChoiceField(queryset=CalibrationVersion.objects.none(), label='Ion chamber calibration')
    electrometer = forms.ModelChoiceField(queryset=CalibrationVersion.objects.none(), label='Electrometer calibration')
    def __init__(self, *args, site, **kwargs):
        super().__init__(*args, **kwargs)
        for key in ['chamber','electrometer']:
            # Only the latest calibration of each active instrument is selectable for new sessions.
            ids = [i.calibrations.order_by('-created_at','-pk').values_list('pk', flat=True).first() for i in Instrument.objects.filter(site=site,kind=key,active=True)]
            self.fields[key].queryset = CalibrationVersion.objects.filter(pk__in=[x for x in ids if x])

class InstrumentForm(forms.Form):
    kind = forms.ChoiceField(choices=Instrument._meta.get_field('kind').choices)
    name = forms.CharField(max_length=160)
    serial = forms.CharField(max_length=100)
    date = forms.DateField(label='Calibration date', widget=forms.DateInput(attrs={'type':'date'}))
    coefficients = forms.JSONField(label='Calibration values and units (JSON)', widget=forms.Textarea(attrs={'rows':4}), initial={'factor': '1', 'unit': 'dimensionless'})
    reason = forms.CharField(widget=forms.Textarea(attrs={'rows':2}))
    def clean_coefficients(self):
        value = self.cleaned_data['coefficients']
        if not isinstance(value, dict): raise forms.ValidationError('Enter a JSON object with named values and units.')
        return value
