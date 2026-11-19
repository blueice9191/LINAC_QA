from django import forms
from .models import Machine
from .workbook_services import MAX_FILE_BYTES


class TemplateForm(forms.Form):
    name=forms.CharField(max_length=160,label='Template name')
    frequency=forms.ChoiceField(choices=[('monthly','Monthly'),('annual','Annual')])
    workbook=forms.FileField(required=False,label='Excel workbook (.xlsx)',widget=forms.ClearableFileInput(attrs={'accept':'.xlsx'}))
    machine=forms.ModelChoiceField(queryset=Machine.objects.none(),required=False,label='Linac to inherit this template')
    revision=forms.IntegerField(min_value=1,required=False,widget=forms.HiddenInput)
    reason=forms.CharField(widget=forms.Textarea(attrs={'rows':2}),label='Reason / change note')
    confirm=forms.BooleanField(required=False,label='Delete this template from the active list. Retain all saved versions and history.')

    def __init__(self,*args,action,machines,**kwargs):
        super().__init__(*args,**kwargs)
        self.action=action
        self.fields['machine'].queryset=machines
        self.fields['machine'].label_from_instance=lambda m:f'{m.site.name} / {m.name}'
        if action!='inherit':self.fields.pop('machine')
        else:self.fields['machine'].required=True
        if action!='add':self.fields.pop('frequency')
        if action not in {'add','edit'}:self.fields.pop('workbook')
        if action=='add':self.fields['workbook'].required=True
        if action=='delete':
            self.fields.pop('name');self.fields['confirm'].required=True
        else:self.fields.pop('confirm')

    def clean_workbook(self):
        upload=self.cleaned_data.get('workbook')
        if upload and upload.size>MAX_FILE_BYTES:raise forms.ValidationError('Choose a workbook up to 25 MB.')
        return upload
