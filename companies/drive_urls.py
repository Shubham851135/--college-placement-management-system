from django.urls import path

from placements import tpo_views as application_views
from . import drive_views as views

app_name = 'drives'

urlpatterns = [
    path('', views.drive_list, name='list'),
    path('add/', views.drive_add, name='add'),
    path('<int:pk>/', views.drive_detail, name='detail'),
    path('<int:pk>/edit/', views.drive_edit, name='edit'),
    path('<int:pk>/delete/', views.drive_delete, name='delete'),
    path('<int:pk>/applicants/', application_views.drive_applicants, name='applicants'),
]