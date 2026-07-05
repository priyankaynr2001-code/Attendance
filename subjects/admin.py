from django.contrib import admin
from .models import Subject, TeacherSubject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'course', 'department', 'semester', 'is_active')
    list_filter = ('course', 'department', 'semester')
    search_fields = ('name', 'code')


@admin.register(TeacherSubject)
class TeacherSubjectAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'subject', 'assigned_date')
    list_filter = ('subject__course',)
    search_fields = ('teacher__employee_id', 'subject__name')
