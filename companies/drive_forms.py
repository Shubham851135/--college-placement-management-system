from django import forms
from django.forms import inlineformset_factory

from accounts.mixins import BootstrapFormMixin
from .models import InterviewRound, PlacementDrive


def date_widget():
    return forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')


class DriveForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PlacementDrive
        fields = ['company', 'job_role', 'location', 'ctc', 'min_cgpa', 'graduation_year',
                  'eligible_branches', 'drive_date', 'deadline', 'vacancies',
                  'required_skills', 'selection_process']
        labels = {
            'ctc': 'CTC (LPA)',
            'min_cgpa': 'Minimum CGPA',
            'graduation_year': 'Eligible graduation year',
            'eligible_branches': 'Eligible branches',
            'deadline': 'Application deadline',
            'vacancies': 'Number of vacancies',
        }
        widgets = {
            'eligible_branches': forms.CheckboxSelectMultiple,
            'drive_date': date_widget(),
            'deadline': date_widget(),
            'required_skills': forms.Textarea(attrs={'rows': 3}),
            'selection_process': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['eligible_branches'].widget.attrs['class'] = 'form-check-input'

    def clean(self):
        cleaned = super().clean()
        deadline, drive_date = cleaned.get('deadline'), cleaned.get('drive_date')
        if deadline and drive_date and deadline > drive_date:
            self.add_error('deadline', 'The application deadline cannot be after the drive date.')
        return cleaned


class RoundForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = InterviewRound
        fields = ['name', 'date']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Aptitude Test'}),
            'date': date_widget(),
        }


RoundFormSet = inlineformset_factory(
    PlacementDrive, InterviewRound, form=RoundForm, fields=['name', 'date'],
    extra=3, can_delete=True)