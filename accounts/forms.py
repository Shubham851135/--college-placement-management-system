from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .mixins import BootstrapFormMixin
from .models import TPOProfile

User = get_user_model()


class EmailLoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 'placeholder': 'you@example.com', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 'placeholder': 'Password',
            'autocomplete': 'current-password'}),
    )

    def clean_username(self):
        return self.cleaned_data['username'].strip().lower()


class TPOCreateForm(BootstrapFormMixin, forms.Form):
    """Lets an existing TPO create another TPO account."""
    name = forms.CharField(max_length=100, label='Full name')
    email = forms.EmailField()
    phone = forms.CharField(max_length=15, required=False)
    password1 = forms.CharField(label='Password', strip=False, widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm password', strip=False,
                                widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_password1(self):
        password = self.cleaned_data['password1']
        validate_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned

    @transaction.atomic
    def save(self):
        data = self.cleaned_data
        user = User.objects.create_user(data['email'], data['password1'], role='tpo')
        TPOProfile.objects.create(user=user, name=' '.join(data['name'].split()),
                                  phone=data['phone'])
        return user
