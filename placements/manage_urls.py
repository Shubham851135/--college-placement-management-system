from django.urls import path

from . import manage_views as views

app_name = 'tpoapps'

urlpatterns = [
    path('<int:pk>/', views.manage_application, name='detail'),
]
