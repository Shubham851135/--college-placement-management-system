from django import forms

from accounts.mixins import BootstrapFormMixin
from .models import MasterStudent, StudentProfile


class MasterStudentForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MasterStudent
        fields = ['enrollment_no', 'name', 'branch', 'graduation_year']
        labels = {'enrollment_no': 'Enrollment number', 'name': 'Full name'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and StudentProfile.objects.filter(
                enrollment_no=self.instance.enrollment_no).exists():
            self.fields['enrollment_no'].disabled = True
            self.fields['enrollment_no'].help_text = (
                'Locked because this student has already registered.')

    def clean_enrollment_no(self):
        if self.fields['enrollment_no'].disabled:
            return self.instance.enrollment_no
        return self.cleaned_data['enrollment_no'].strip().upper()

    def clean_name(self):
        return ' '.join(self.cleaned_data['name'].split())

    def clean_graduation_year(self):
        year = self.cleaned_data['graduation_year']
        if not 2000 <= year <= 2100:
            raise forms.ValidationError('Enter a valid year.')
        return year


class MasterUploadForm(BootstrapFormMixin, forms.Form):
    file = forms.FileField(label='CSV file')

    def clean_file(self):
        f = self.cleaned_data['file']
        if not f.name.lower().endswith('.csv'):
            raise forms.ValidationError('Please upload a .csv file.')
        if f.size > 1_000_000:
            raise forms.ValidationError('File is too large (maximum 1 MB).')
        return f