from datetime import datetime
from django import forms
from .models import WorkbookTemplateVersion


class MonthField(forms.CharField):
    widget=forms.DateInput(attrs={'type':'month'},format='%Y-%m')
    def to_python(self,value):
        value=super().to_python(value)
        try:return datetime.strptime(value,'%Y-%m').date()
        except (TypeError,ValueError):raise forms.ValidationError('Select a valid QA month and year.')


class StartWorkbookForm(forms.Form):
    source=forms.ModelChoiceField(queryset=WorkbookTemplateVersion.objects.none(),label='Linac template')
    run_date=forms.DateField(widget=forms.DateInput(attrs={'type':'date'}),label='Run date')
    label=forms.CharField(max_length=160,label='Run label',help_text='Distinguish repeat runs, for example “November 25 — repeat QA”.')

    def __init__(self,*args,sources,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['source'].queryset=sources
        self.fields['source'].label_from_instance=lambda v:f'{v.template.name} — version {v.number}'
