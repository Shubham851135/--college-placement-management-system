from datetime import date

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from accounts.mixins import BootstrapFormMixin
from .models import SEMESTER_CHOICES, Branch, MasterStudent, StudentProfile, phone_validator

User = get_user_model()


def normalize_name(value):
    return ' '.join(value.split()).casefold()


class StudentRegistrationForm(BootstrapFormMixin, forms.Form):
    name = forms.CharField(max_length=100, label='Full name')
    email = forms.EmailField()
    phone = forms.CharField(max_length=10, validators=[phone_validator], label='Phone number')
    enrollment_no = forms.CharField(max_length=30, label='Enrollment number')
    branch = forms.ModelChoiceField(queryset=Branch.objects.all(), empty_label='Select branch')
    semester = forms.TypedChoiceField(
        choices=[('', 'Select semester')] + SEMESTER_CHOICES, coerce=int)
    cgpa = forms.DecimalField(max_digits=4, decimal_places=2, min_value=0, max_value=10,
                              label='CGPA')
    graduation_year = forms.TypedChoiceField(choices=[], coerce=int)
    password1 = forms.CharField(label='Password', strip=False, widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm password', strip=False,
                                widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        year = date.today().year
        self.fields['graduation_year'].choices = (
            [('', 'Select year')] + [(y, y) for y in range(year - 1, year + 6)])
        self.master = None

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_enrollment_no(self):
        return self.cleaned_data['enrollment_no'].strip()

    def clean_password1(self):
        password = self.cleaned_data['password1']
        validate_password(password)
        return password

    def clean(self):
        cleaned = super().clean()

        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')

        enrollment = cleaned.get('enrollment_no')
        name = cleaned.get('name')
        branch = cleaned.get('branch')
        year = cleaned.get('graduation_year')

        if enrollment and name and branch and year:
            master = MasterStudent.objects.filter(enrollment_no__iexact=enrollment).first()
            if (master is None
                    or normalize_name(master.name) != normalize_name(name)
                    or master.branch_id != branch.id
                    or master.graduation_year != year):
                raise forms.ValidationError(
                    'We could not verify your details against the college records. '
                    'Check your enrollment number, name, branch and graduation year, '
                    'or contact the TPO.')
            if StudentProfile.objects.filter(enrollment_no__iexact=master.enrollment_no).exists():
                raise forms.ValidationError(
                    'An account already exists for this enrollment number. '
                    'Try logging in, or contact the TPO.')
            self.master = master
        return cleaned

    @transaction.atomic
    def save(self):
        data = self.cleaned_data
        user = User.objects.create_user(data['email'], data['password1'], role='student')
        StudentProfile.objects.create(
            user=user,
            name=self.master.name,
            phone=data['phone'],
            enrollment_no=self.master.enrollment_no,
            branch=self.master.branch,
            semester=data['semester'],
            cgpa=data['cgpa'],
            graduation_year=self.master.graduation_year,
        )
        return user


class StudentProfileForm(BootstrapFormMixin, forms.ModelForm):
    """Students can edit only these fields. The rest come from college records."""

    class Meta:
        model = StudentProfile
        fields = ['phone', 'semester', 'cgpa']