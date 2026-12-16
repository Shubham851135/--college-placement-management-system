from decimal import Decimal

from django import forms

from accounts.mixins import BootstrapFormMixin
from .models import Application, RoundResult, SelectionRecord

PROGRESS_STATUSES = ('applied', 'shortlisted', 'assessment_completed', 'interview_scheduled')
PROGRESS_CHOICES = [(v, l) for v, l in Application.Status.choices if v in PROGRESS_STATUSES]


class StatusForm(BootstrapFormMixin, forms.Form):
    status = forms.ChoiceField(choices=PROGRESS_CHOICES)


class DecisionForm(BootstrapFormMixin, forms.Form):
    decision = forms.ChoiceField(
        choices=[('', 'Select decision')] + SelectionRecord.Decision.choices)
    ctc_offered = forms.DecimalField(
        required=False, max_digits=6, decimal_places=2, min_value=Decimal('0.01'),
        label='CTC offered (LPA)',
        help_text='Used only for Selected. Leave empty to use the drive CTC.')


class RoundResultsForm(forms.Form):
    """One result and one remarks field for every round of the drive."""

    def __init__(self, rounds, existing, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.round_rows = []
        for r in rounds:
            current = existing.get(r.id)
            result_name, remarks_name = f'result_{r.id}', f'remarks_{r.id}'
            self.fields[result_name] = forms.ChoiceField(
                choices=RoundResult.Result.choices,
                initial=current.result if current else RoundResult.Result.PENDING.value,
                widget=forms.Select(attrs={'class': 'form-select'}))
            self.fields[remarks_name] = forms.CharField(
                required=False, max_length=200,
                initial=current.remarks if current else '',
                widget=forms.TextInput(attrs={'class': 'form-control',
                                              'placeholder': 'Remarks (optional)'}))
            self.round_rows.append((r, self[result_name], self[remarks_name]))
