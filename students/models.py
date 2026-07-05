from django.db import models
from accounts.models import User
from courses.models import Course
from departments.models import Department


class Student(models.Model):
    """Student profile linked to a user account."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='student_profile'
    )
    roll_number = models.CharField(max_length=20, unique=True)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='students'
    )
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='students'
    )
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    enrollment_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f'{self.roll_number} - {self.user.get_full_name() or self.user.username}'

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username
