from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'teacher', 'date', 'status')
    list_filter = ('date', 'status', 'subject')
    search_fields = ('student__roll_number', 'subject__name')
    date_hierarchy = 'date'
