from django.urls import path

from . import master_views as views

app_name = 'masterlist'

urlpatterns = [
    path('', views.master_list, name='list'),
    path('add/', views.master_add, name='add'),
    path('<int:pk>/edit/', views.master_edit, name='edit'),
    path('<int:pk>/delete/', views.master_delete, name='delete'),
    path('upload/', views.master_upload, name='upload'),
    path('sample.csv', views.master_sample_csv, name='sample'),
]