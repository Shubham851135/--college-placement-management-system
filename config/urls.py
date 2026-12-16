from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('tpo/', include('dashboard.urls')),
    path('tpo/master-list/', include('students.master_urls')),
    path('tpo/students/', include('students.tpo_urls')),
    path('tpo/companies/', include('companies.urls')),
    path('tpo/drives/', include('companies.drive_urls')),
    path('tpo/applications/', include('placements.manage_urls')),
    path('tpo/reports/', include('reports.urls')),
    path('tpo/staff/', include('accounts.staff_urls')),
    path('student/', include('students.urls')),
    path('student/', include('placements.urls')),
]
