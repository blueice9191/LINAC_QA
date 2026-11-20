from django import forms
from .workbook_services import MAX_FILE_BYTES
from .marked_workbooks import ROLES


class MarkedUploadForm(forms.Form):
    workbook=forms.FileField(label='Color-marked monthly workbook',widget=forms.ClearableFileInput(attrs={'accept':'.xlsx'}))
    def clean_workbook(self):
        upload=self.cleaned_data['workbook']
        if upload.size>MAX_FILE_BYTES:raise forms.ValidationError('Choose a workbook up to 25 MB.')
        return upload


class PreparationReviewForm(forms.Form):
    confirmed=forms.BooleanField(label='I reviewed the proposed section labels and new-field metadata. Existing tracking identities will be preserved.')
    def __init__(self,*args,plan,**kwargs):
        super().__init__(*args,**kwargs)
        self.section_rows=[];self.field_rows=[]
        for i,section in enumerate(plan['sections']):
            key=f'section_{i}';self.fields[key]=forms.CharField(max_length=140,initial=section['label'],label=f'{section["code"]} report label')
            self.section_rows.append({'section':section,'field':self[key]})
        for i,item in enumerate(plan['fields']):
            if item['existing'] and not item.get('needs_review'):continue
            field=item['field'];key=f'field_{i}'
            included=f'include_{i}'
            if not item['existing']:self.fields[included]=forms.BooleanField(required=False,initial=True,label=item['name']+' track this new field')
            self.fields[key]=forms.CharField(max_length=180,initial=field['label'],label=item['name']+' display label')
            row={'item':item,'label':self[key],'included':self[included] if not item['existing'] else None}
            if item['section'] is not None:
                role=f'role_{i}';unit=f'unit_{i}'
                self.fields[role]=forms.ChoiceField(choices=[(r,r.capitalize()) for r in ROLES],initial=field['role'],label=item['name']+' role')
                self.fields[unit]=forms.CharField(max_length=80,required=False,initial=field.get('unit') or '',label=item['name']+' unit')
                row.update(role=self[role],unit=self[unit])
            self.field_rows.append(row)
