from django.contrib import admin
from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'department', 'duration_years', 'is_active')
    list_filter = ('department', 'is_active')
    search_fields = ('name', 'code')
