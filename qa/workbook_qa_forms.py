from datetime import datetime
from django import forms
from .models import WorkbookTemplateVersion
from .workbook_services import MAX_FILE_BYTES


class MonthField(forms.CharField):
    widget=forms.DateInput(attrs={'type':'month'},format='%Y-%m')
    def to_python(self,value):
        value=super().to_python(value)
        try:return datetime.strptime(value,'%Y-%m').date()
        except (TypeError,ValueError):raise forms.ValidationError('Select a valid QA month and year.')


class StartWorkbookForm(forms.Form):
    source=forms.ModelChoiceField(queryset=WorkbookTemplateVersion.objects.none(),label='Monthly linac template')
    period=MonthField(label='QA month')
    run_date=forms.DateField(widget=forms.DateInput(attrs={'type':'date'}),label='Run date')
    label=forms.CharField(max_length=160,label='Run label',help_text='Distinguish repeat runs, for example “November 25 — repeat QA”.')

    def __init__(self,*args,sources,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['source'].queryset=sources
        self.fields['source'].label_from_instance=lambda v:f'{v.template.name} — version {v.number}'

    def clean(self):
        data=super().clean();period=data.get('period');run=data.get('run_date')
        if period and run and (period.year,period.month)!=(run.year,run.month):
            self.add_error('run_date','Choose a run date within the QA month.')
        return data


class UploadWorkbookForm(forms.Form):
    revision=forms.IntegerField(min_value=1,widget=forms.HiddenInput)
    workbook=forms.FileField(label='Saved Excel workbook (.xlsx)',widget=forms.ClearableFileInput(attrs={'accept':'.xlsx'}))
    excel_saved=forms.BooleanField(label='I recalculated and saved this workbook in desktop Excel.')
    reason=forms.CharField(label='Reason / change note',widget=forms.Textarea(attrs={'rows':2}))

    def clean_workbook(self):
        upload=self.cleaned_data['workbook']
        if upload.size>MAX_FILE_BYTES:raise forms.ValidationError('Choose a workbook up to 25 MB.')
        return upload
