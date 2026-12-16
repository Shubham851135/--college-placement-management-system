from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.tpo_home, name='tpo_home'),
    path('chart-data/', views.chart_data, name='chart_data'),
]