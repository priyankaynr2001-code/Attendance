"""Attendance calculation and query utilities."""

from django.db.models import Count, Q


PRESENT_STATUSES = ['present', 'late']


def get_attendance_stats(queryset):
    """Return present, absent, late counts and percentage from a queryset."""
    total = queryset.count()
    if total == 0:
        return {'total': 0, 'present': 0, 'absent': 0, 'late': 0, 'percentage': 0.0}
    present = queryset.filter(status__in=PRESENT_STATUSES).count()
    absent = queryset.filter(status='absent').count()
    late = queryset.filter(status='late').count()
    percentage = round((present / total) * 100, 2)
    return {
        'total': total,
        'present': present,
        'absent': absent,
        'late': late,
        'percentage': percentage,
    }


def get_student_subject_percentage(student, subject):
    """Calculate attendance percentage for a student in a subject."""
    from attendance.models import Attendance
    records = Attendance.objects.filter(student=student, subject=subject)
    return get_attendance_stats(records)


def get_student_overall_percentage(student):
    """Calculate overall attendance percentage for a student."""
    from attendance.models import Attendance
    records = Attendance.objects.filter(student=student)
    return get_attendance_stats(records)


def get_subject_wise_attendance(student):
    """Return list of dicts with subject and stats for a student."""
    from attendance.models import Attendance
    from subjects.models import Subject
    subjects = Subject.objects.filter(
        attendances__student=student
    ).distinct()
    result = []
    for subject in subjects:
        stats = get_student_subject_percentage(student, subject)
        result.append({'subject': subject, **stats})
    return result
