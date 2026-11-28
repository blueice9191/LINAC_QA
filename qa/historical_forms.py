from django import forms
from .models import WorkbookTemplateVersion

class MultipleInput(forms.ClearableFileInput):allow_multiple_selected=True
class MultipleFiles(forms.FileField):
    def clean(self,data,initial=None):return [super(MultipleFiles,self).clean(v,initial) for v in (data if isinstance(data,(list,tuple)) else [data])]

class HistoricalUploadForm(forms.Form):
    source=forms.ModelChoiceField(queryset=WorkbookTemplateVersion.objects.none(),label='Active monthly linac template')
    files=MultipleFiles(label='Older monthly spreadsheets (.xlsx)',widget=MultipleInput(attrs={'accept':'.xlsx'}))
    def __init__(self,*args,sources,**kwargs):
        super().__init__(*args,**kwargs);self.fields['source'].queryset=sources
        self.fields['source'].label_from_instance=lambda v:f'{v.template.name} - version {v.number}'
        if sources.count()==1:self.fields['source'].initial=sources.first();self.fields['source'].widget=forms.HiddenInput()

class HistoricalReviewForm(forms.Form):
    confirmed=forms.BooleanField(label='I confirm these workbooks belong to this linac and have reviewed the proposed names, output dates, units and historical test methods.')
    def __init__(self,*args,items,**kwargs):
        super().__init__(*args,**kwargs);self.items=items;self.rows=[]
        for item in items:
            prefix=f'i{item.pk}_';self.fields[prefix+'include']=forms.BooleanField(required=False,initial=True,label='Import this workbook')
            self.fields[prefix+'plan_token']=forms.CharField(widget=forms.HiddenInput(),initial=item.plan['review_token'])
            self.fields[prefix+'date']=forms.DateField(required=False,initial=item.plan.get('date'),label='Output page date / QA run date',widget=forms.DateInput(attrs={'type':'date'}))
            self.fields[prefix+'reason']=forms.CharField(required=False,max_length=500,label='Reason if output date is missing or overridden')
            bindings=[]
            for n,field in enumerate(item.plan['fields']):
                key=prefix+f'cell{n}';self.fields[key]=forms.CharField(required=False,max_length=240,initial=field['binding'],disabled=field['existing'],label=field['name'])
                bindings.append({'field':self[key],'proposal':field})
            self.rows.append({'item':item,'token':self[prefix+'plan_token'],'include':self[prefix+'include'],'date':self[prefix+'date'],'reason':self[prefix+'reason'],'bindings':bindings})
    def clean(self):
        data=super().clean();self.reviews={}
        for item in self.items:
            p=f'i{item.pk}_';included=data.get(p+'include',False)
            if data.get(p+'plan_token')!=item.plan['review_token']:self.add_error(None,'The preview changed. Reload the page and review its current labels/bindings.')
            if included and not data.get(p+'date'):self.add_error(p+'date','An output/run date is required for filing.')
            self.reviews[item.pk]={'include':included,'plan_token':data.get(p+'plan_token'),'date':data.get(p+'date'),'reason':data.get(p+'reason',''),'bindings':{f['name']:data.get(p+f'cell{n}','') for n,f in enumerate(item.plan['fields'])}}
        return data
