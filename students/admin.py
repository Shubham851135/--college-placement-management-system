from django.contrib import admin

from .models import Branch, MasterStudent, StudentProfile


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')


@admin.register(MasterStudent)
class MasterStudentAdmin(admin.ModelAdmin):
    list_display = ('enrollment_no', 'name', 'branch', 'graduation_year')
    list_filter = ('branch', 'graduation_year')
    search_fields = ('enrollment_no', 'name')


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'enrollment_no', 'branch', 'graduation_year', 'cgpa')
    list_filter = ('branch', 'graduation_year')
    search_fields = ('name', 'enrollment_no', 'user__email')