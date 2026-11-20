from django import forms
from .workbook_qa_forms import MonthField


class CompletionForm(forms.Form):
    revision=forms.IntegerField(min_value=1,widget=forms.HiddenInput)
    imported=forms.IntegerField(min_value=1,widget=forms.HiddenInput)
    acknowledged=forms.BooleanField(label='I reviewed the imported values and issues, including workbook identity, saved results and catalog compatibility.')
    reason=forms.CharField(label='Completion / correction note',widget=forms.Textarea(attrs={'rows':2}))


class TrendRangeForm(forms.Form):
    from_month=MonthField(label='From month')
    to_month=MonthField(label='To month')
    sections=forms.MultipleChoiceField(required=False,widget=forms.CheckboxSelectMultiple,label='Test sections',help_text='Choose sections, or leave all unchecked to include every catalog section.')

    def __init__(self,*args,groups,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['sections'].choices=[(g['group_id'],g['display_label']) for g in groups]

    def clean(self):
        values=super().clean();lower=values.get('from_month');upper=values.get('to_month')
        if lower and upper and lower>upper:self.add_error('to_month','To month must be on or after From month.')
        return values
