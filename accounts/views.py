from django.shortcuts import render

# Create your views here.
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.urls import reverse

from .forms import EmailLoginForm


def role_home(user):
    return 'dashboard:tpo_home' if user.role == 'tpo' else 'students:home'


def home(request):
    if request.user.is_authenticated:
        return redirect(role_home(request.user))
    return redirect('accounts:login')


class LoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = EmailLoginForm
    redirect_authenticated_user = True

    def get_default_redirect_url(self):
        return reverse(role_home(self.request.user))