from django.contrib import admin

from .models import Application, RoundResult, SelectionRecord


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'drive', 'status', 'applied_at')
    list_filter = ('status',)
    search_fields = ('student__name', 'student__enrollment_no', 'drive__company__name')


@admin.register(SelectionRecord)
class SelectionRecordAdmin(admin.ModelAdmin):
    list_display = ('application', 'status', 'ctc_offered', 'decided_at')
    list_filter = ('status',)


admin.site.register(RoundResult)
