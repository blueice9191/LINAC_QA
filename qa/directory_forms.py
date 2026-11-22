from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Site, Machine

class SiteTextForm(forms.ModelForm):
    class Meta:
        model = Site
        fields = ['name']
        labels = {'name':'Site name'}

class LinacTextForm(forms.ModelForm):
    def __init__(self,*args,identity_editable=True,**kwargs):
        super().__init__(*args,**kwargs)
        if not identity_editable:
            self.fields["name"].disabled=True; self.fields["serial"].disabled=True; self.fields["mlc_type"].disabled=True
        self.fields["dicom_location"].widget.attrs.update({"data-dicom-location":"", "placeholder":"Optional — choose a folder"})

    def clean_dicom_location(self):
        value=self.cleaned_data["dicom_location"].strip()
        if any(ord(c)<32 for c in value): raise forms.ValidationError("Use a folder path without control characters.")
        return value

    class Meta:
        model = Machine
        fields = ['name','serial','mlc_type','dicom_location']
        labels = {'name':'Linac name','serial':'Serial number','mlc_type':'MLC type','dicom_location':'DICOM Images Location'}

class SiteLinacPicker:
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['sites']=forms.ModelMultipleChoiceField(queryset=Site.objects.filter(is_deleted=False).order_by('name','pk'),required=False,widget=forms.CheckboxSelectMultiple)
        self.fields['machines']=forms.ModelMultipleChoiceField(queryset=Machine.objects.filter(is_deleted=False,site__is_deleted=False).select_related('site').order_by('site__name','name','pk'),required=False,widget=forms.CheckboxSelectMultiple,label='Linacs')
        self.fields['assignment_picker']=forms.CharField(initial='1',required=False,widget=forms.HiddenInput)

    def clean(self):
        cleaned=super().clean()
        submitted=bool(self.data.get('assignment_picker') or 'sites' in self.data or 'machines' in self.data)
        cleaned['_assignments_submitted']=submitted
        if submitted and 'sites' in cleaned and 'machines' in cleaned:
            site_ids={s.pk for s in cleaned['sites']}
            if any(m.site_id not in site_ids for m in cleaned['machines']):
                self.add_error('machines','Select the parent site for every selected linac.')
        return cleaned

    @property
    def assignment_groups(self):
        selected_sites={str(x) for x in (self['sites'].value() or [])}
        selected_machines={str(x) for x in (self['machines'].value() or [])}
        groups=[]
        machines=list(self.fields['machines'].queryset)
        for site in self.fields['sites'].queryset:
            groups.append({'site':site,'checked':str(site.pk) in selected_sites,
                'linacs':[{'machine':m,'checked':str(m.pk) in selected_machines} for m in machines if m.site_id==site.pk]})
        return groups

class UserTextForm(SiteLinacPicker,forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ['username','first_name','last_name','email']
        labels = {'first_name':'First / display name','last_name':'Last name'}

class NewUserForm(SiteLinacPicker,UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ['username','first_name','last_name','email']

class ConfirmForm(forms.Form):
    confirm = forms.BooleanField(label='I confirm this action for the selected entry.')

class PrivilegeForm(forms.Form):
    privilege = forms.ChoiceField(choices=[('regular','Regular user'),('admin','Administrator')])

class AssignmentForm(SiteLinacPicker,forms.Form):
    pass

class AssignmentReviewForm(ConfirmForm):
    request_id=forms.IntegerField(min_value=1,widget=forms.HiddenInput)
    note=forms.CharField(required=False,label='Review note (optional)',widget=forms.Textarea(attrs={'rows':2}))

def with_revision(form,revision):
    form.fields['revision'] = forms.IntegerField(min_value=1,widget=forms.HiddenInput,initial=revision)
    return form
