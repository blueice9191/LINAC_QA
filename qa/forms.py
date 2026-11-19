from django import forms

class NewSessionForm(forms.Form):
    frequency=forms.ChoiceField(choices=[('monthly','Monthly QA'),('annual','Annual QA')])
    period=forms.DateField(label='Reporting period',widget=forms.DateInput(attrs={'type':'date'}))
    qa_date=forms.DateField(label='QA date',widget=forms.DateInput(attrs={'type':'date'}))
