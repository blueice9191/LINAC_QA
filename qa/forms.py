from django import forms
from .instrument_forms import InstrumentSelectionForm

class NewSessionForm(InstrumentSelectionForm):
    frequency=forms.ChoiceField(choices=[('monthly','Monthly QA'),('annual','Annual QA')])
    period=forms.DateField(label='Reporting period',widget=forms.DateInput(attrs={'type':'date'}))
    qa_date=forms.DateField(label='QA date',widget=forms.DateInput(attrs={'type':'date','data-qa-date':''}))
    field_order=['frequency','period','qa_date','chamber','electrometer','electrometer_range']
