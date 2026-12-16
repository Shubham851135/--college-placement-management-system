from django.urls import path

from . import staff_views as views

app_name = 'staff'

urlpatterns = [
    path('', views.staff_list, name='list'),
    path('add/', views.staff_add, name='add'),
    path('<int:pk>/toggle/', views.staff_toggle_active, name='toggle'),
]