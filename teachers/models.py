from django.db import models
from accounts.models import User
from departments.models import Department


class Teacher(models.Model):
    """Teacher profile linked to a user account."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='teacher_profile'
    )
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='teachers'
    )
    qualification = models.CharField(max_length=100, blank=True)
    joining_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['employee_id']

    def __str__(self):
        return f'{self.employee_id} - {self.user.get_full_name() or self.user.username}'

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username
