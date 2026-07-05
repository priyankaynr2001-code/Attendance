from datetime import date

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.db.models import Count
from django.utils import timezone

from students.models import Student
from teachers.models import Teacher
from subjects.models import Subject, TeacherSubject
from attendance.models import Attendance
from attendance.utils import get_student_overall_percentage, get_subject_wise_attendance


@login_required
def home(request):
    user = request.user
    if user.is_admin_user:
        return admin_dashboard(request)
    if user.is_teacher_user:
        return teacher_dashboard(request)
    if user.is_student_user:
        return student_dashboard(request)
    return redirect('accounts:login')


def admin_dashboard(request):
    today = date.today()
    today_attendance = Attendance.objects.filter(date=today)
    total_present = today_attendance.filter(status__in=['present', 'late']).count()
    total_absent = today_attendance.filter(status='absent').count()

    context = {
        'total_students': Student.objects.filter(is_active=True).count(),
        'total_teachers': Teacher.objects.filter(is_active=True).count(),
        'total_subjects': Subject.objects.filter(is_active=True).count(),
        'today_attendance_count': today_attendance.count(),
        'today_present': total_present,
        'today_absent': total_absent,
        'recent_attendance': Attendance.objects.select_related(
            'student', 'subject'
        )[:10],
        'attendance_by_status': Attendance.objects.values('status').annotate(
            count=Count('id')
        ),
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


def teacher_dashboard(request):
    teacher = request.user.teacher_profile
    today = date.today()
    assignments = TeacherSubject.objects.filter(
        teacher=teacher
    ).select_related('subject', 'subject__course')
    subject_ids = assignments.values_list('subject_id', flat=True)
    today_records = Attendance.objects.filter(
        teacher=teacher, date=today
    ).select_related('student', 'subject')

    context = {
        'assignments': assignments,
        'today_records': today_records,
        'today_count': today_records.count(),
        'recent_attendance': Attendance.objects.filter(
            teacher=teacher
        ).select_related('student', 'subject')[:10],
    }
    return render(request, 'dashboard/teacher_dashboard.html', context)


def student_dashboard(request):
    student = request.user.student_profile
    overall = get_student_overall_percentage(student)
    subject_wise = get_subject_wise_attendance(student)
    recent = Attendance.objects.filter(student=student).select_related('subject')[:10]

    context = {
        'overall': overall,
        'subject_wise': subject_wise,
        'recent_attendance': recent,
    }
    return render(request, 'dashboard/student_dashboard.html', context)
