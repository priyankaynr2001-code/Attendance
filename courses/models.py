from django.db import models
from departments.models import Department


class Course(models.Model):
    """Academic course/program offered by a department."""

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='courses'
    )
    duration_years = models.PositiveIntegerField(default=2)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['name', 'department']

    def __str__(self):
        return f'{self.name} ({self.code})'
