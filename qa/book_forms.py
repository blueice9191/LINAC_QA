from django import forms
from .book_services import validate_book_label
from .workbook_qa_forms import MonthField
from .models import WorkbookTemplateVersion

class BookForm(forms.Form):
    label=forms.CharField(max_length=64,label='Book edge text',help_text='Use a unique label, such as 2026 or 2026 — Follow-up. This also names the book folder.')
    def clean_label(self):return validate_book_label(self.cleaned_data['label'])

class BookQAForm(forms.Form):
    month=MonthField(label='QA month')
    year=forms.IntegerField(min_value=1,max_value=9999,label='QA year')
    run_date=forms.DateField(widget=forms.DateInput(attrs={'type':'date'}),label='Run date')
    source=forms.ModelChoiceField(queryset=WorkbookTemplateVersion.objects.none(),label='Linac template')
    label=forms.CharField(max_length=160,required=False,label='Run label (optional)')
    def __init__(self,*args,sources,frequency,**kwargs):
        self.frequency=frequency;super().__init__(*args,**kwargs)
        self.fields.pop('year' if frequency=='monthly' else 'month')
        self.fields['source'].queryset=sources
        self.fields['source'].label_from_instance=lambda v:f'{v.template.name} — version {v.number}'
        if sources.count()==1:self.fields['source'].widget=forms.HiddenInput()
    def clean(self):
        data=super().clean();run_date=data.get('run_date')
        if run_date:
            if self.frequency=='monthly' and data.get('month') and (run_date.year,run_date.month)!=(data['month'].year,data['month'].month):
                self.add_error('run_date','Choose a run date in the selected QA month.')
            if self.frequency=='annual' and data.get('year') and run_date.year!=data['year']:
                self.add_error('run_date','Choose a run date in the selected QA year.')
            data['label']=data.get('label') or run_date.strftime('%B %d, %Y')
        return data


class EditBookForm(BookForm):
    revision=forms.IntegerField(min_value=1,widget=forms.HiddenInput)

class DeleteBookForm(forms.Form):
    token=forms.CharField(widget=forms.HiddenInput)
    confirm=forms.BooleanField(label='I confirm permanent deletion of this entire book folder, its files, QA records and affected reports.')
