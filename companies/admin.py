from django.contrib import admin

from .models import Company, InterviewRound, PlacementDrive


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'website', 'created_at')
    search_fields = ('name',)


class InterviewRoundInline(admin.TabularInline):
    model = InterviewRound
    extra = 1


@admin.register(PlacementDrive)
class PlacementDriveAdmin(admin.ModelAdmin):
    list_display = ('company', 'job_role', 'ctc', 'drive_date', 'deadline')
    list_filter = ('company', 'graduation_year')
    search_fields = ('company__name', 'job_role')
    filter_horizontal = ('eligible_branches',)
    inlines = [InterviewRoundInline]