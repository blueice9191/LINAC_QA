from django import forms
from .workbook_qa_forms import MonthField


class TrendRangeForm(forms.Form):
    from_month=MonthField(label='From month')
    to_month=MonthField(label='To month')
    sections=forms.MultipleChoiceField(required=False,widget=forms.CheckboxSelectMultiple,label='Test sections',help_text='Choose sections, or leave all unchecked to include every catalog section.')

    use_current_tracking=forms.BooleanField(required=False,initial=True,label='Use current linac template tracking selection',help_text='Uncheck to include historical workbook tracking. Existing saved reports never change.')
    tracking_template=forms.TypedChoiceField(coerce=int,empty_value=None,required=False,label='Active monthly tracking template',help_text='Required when more than one monthly template is active.')

    included_runs=forms.TypedMultipleChoiceField(coerce=int,required=False,widget=forms.CheckboxSelectMultiple,label='Workbooks to trend')

    def __init__(self,*args,groups,runs=(),templates=(),**kwargs):
        super().__init__(*args,**kwargs)
        templates=list(templates)
        self.fields['tracking_template'].choices=[('', 'Choose a template')]+[(t.pk,t.name) for t in templates]
        if len(templates)==1:self.initial.setdefault('tracking_template',templates[0].pk)
        self.fields['included_runs'].choices=[(r.pk,f'{r.period:%Y-%m} · {r.label} · {r.run_date:%b %d, %Y} · {r.editor.get_full_name() or r.editor.username}') for r in runs]
        self.fields['sections'].choices=[(g['group_id'],g['display_label']) for g in groups]

    def clean(self):
        values=super().clean();lower=values.get('from_month');upper=values.get('to_month')
        if lower and upper and lower>upper:self.add_error('to_month','To month must be on or after From month.')
        return values
