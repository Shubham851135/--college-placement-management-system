from django.urls import path

from . import tpo_views as views

app_name = 'tpostudents'

urlpatterns = [
    path('', views.student_list, name='list'),
    path('<int:pk>/', views.student_detail, name='detail'),
    path('<int:pk>/toggle/', views.student_toggle_active, name='toggle'),
]