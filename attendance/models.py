from django.db import models
from django.core.exceptions import ValidationError
from students.models import Student
from subjects.models import Subject
from teachers.models import Teacher


class Attendance(models.Model):
    """Daily attendance record per student per subject."""

    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LATE = 'late', 'Late'

    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name='attendances'
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.CASCADE, related_name='attendances'
    )
    teacher = models.ForeignKey(
        Teacher, on_delete=models.CASCADE, related_name='marked_attendances'
    )
    date = models.DateField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PRESENT
    )
    remarks = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', 'student__roll_number']
        unique_together = ['student', 'subject', 'date']
        verbose_name_plural = 'Attendance records'

    def __str__(self):
        return f'{self.student.roll_number} - {self.subject.code} - {self.date} ({self.status})'

    def clean(self):
        """Prevent duplicate attendance for same student, subject, and date."""
        qs = Attendance.objects.filter(
            student=self.student,
            subject=self.subject,
            date=self.date,
        )
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        if qs.exists():
            raise ValidationError(
                'Attendance already exists for this student, subject, and date.'
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
