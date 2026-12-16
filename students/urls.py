from django.urls import path

from . import views

app_name = 'students'

urlpatterns = [
    path('', views.student_home, name='home'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
]