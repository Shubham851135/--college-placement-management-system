from django.urls import path

from . import detail_views, views

app_name = 'placements'

urlpatterns = [
    path('drives/', views.drive_list, name='drive_list'),
    path('drives/<int:pk>/', views.drive_detail, name='drive_detail'),
    path('drives/<int:pk>/apply/', views.drive_apply, name='drive_apply'),
    path('applications/', views.my_applications, name='my_applications'),
    path('applications/<int:pk>/', detail_views.application_detail, name='application_detail'),
    path('applications/<int:pk>/withdraw/', views.application_withdraw,
         name='application_withdraw'),
]
