from django import forms

from accounts.mixins import BootstrapFormMixin
from .models import Company


class CompanyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'description', 'website']
        labels = {'name': 'Company name'}
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'website': forms.URLInput(attrs={'placeholder': 'https://www.example.com'}),
        }

    def clean_name(self):
        return ' '.join(self.cleaned_data['name'].split())