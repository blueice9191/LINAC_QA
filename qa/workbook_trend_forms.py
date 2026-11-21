from django import forms
from .workbook_qa_forms import MonthField


class TrendRangeForm(forms.Form):
    from_month=MonthField(label='From month')
    to_month=MonthField(label='To month')
    sections=forms.MultipleChoiceField(required=False,widget=forms.CheckboxSelectMultiple,label='Test sections',help_text='Choose sections, or leave all unchecked to include every catalog section.')

    included_runs=forms.TypedMultipleChoiceField(coerce=int,required=False,widget=forms.CheckboxSelectMultiple,label='Workbooks to trend')

    def __init__(self,*args,groups,runs=(),**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['included_runs'].choices=[(r.pk,f'{r.period:%Y-%m} · {r.label} · {r.run_date:%b %d, %Y} · {r.editor.get_full_name() or r.editor.username}') for r in runs]
        self.fields['sections'].choices=[(g['group_id'],g['display_label']) for g in groups]

    def clean(self):
        values=super().clean();lower=values.get('from_month');upper=values.get('to_month')
        if lower and upper and lower>upper:self.add_error('to_month','To month must be on or after From month.')
        return values
