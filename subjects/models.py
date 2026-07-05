from django.db import models
from courses.models import Course
from departments.models import Department
from teachers.models import Teacher


class Subject(models.Model):
    """Subject offered under a course."""

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='subjects'
    )
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='subjects'
    )
    credits = models.PositiveIntegerField(default=3)
    semester = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Subjects'

    def __str__(self):
        return f'{self.name} ({self.code})'


class TeacherSubject(models.Model):
    """Maps teachers to subjects they teach."""

    teacher = models.ForeignKey(
        Teacher, on_delete=models.CASCADE, related_name='assignments'
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name='teacher_assignments'
    )
    assigned_date = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ['teacher', 'subject']
        verbose_name = 'Teacher Subject Assignment'

    def __str__(self):
        return f'{self.teacher} → {self.subject}'
