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
    class Meta:
        model = Machine
        fields = ['name','serial']
        labels = {'name':'Linac name','serial':'Serial number'}

class UserTextForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ['username','first_name','last_name','email']
        labels = {'first_name':'First / display name','last_name':'Last name'}

class NewUserForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ['username','first_name','last_name','email']

class ConfirmForm(forms.Form):
    confirm = forms.BooleanField(label='I confirm this action for the selected entry.')

class PrivilegeForm(forms.Form):
    privilege = forms.ChoiceField(choices=[('regular','Regular user'),('admin','Administrator')])

class AssignmentForm(forms.Form):
    sites = forms.ModelMultipleChoiceField(queryset=Site.objects.none(),required=False,widget=forms.CheckboxSelectMultiple)
    machines = forms.ModelMultipleChoiceField(queryset=Machine.objects.none(),required=False,widget=forms.CheckboxSelectMultiple,label='Linacs')
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['sites'].queryset = Site.objects.filter(is_deleted=False).order_by('name','pk')
        self.fields['machines'].queryset = Machine.objects.filter(is_deleted=False,site__is_deleted=False).select_related('site').order_by('site__name','name','pk')

def with_revision(form,revision):
    form.fields['revision'] = forms.IntegerField(min_value=1,widget=forms.HiddenInput,initial=revision)
    return form
