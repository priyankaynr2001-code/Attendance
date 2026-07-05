from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings
from django.core.exceptions import ValidationError

from accounts.decorators import admin_required, teacher_required
from students.models import Student
from subjects.models import TeacherSubject
from teachers.models import Teacher
from .forms import AttendanceForm, BulkAttendanceForm, AttendanceSearchForm
from .models import Attendance
from .utils import get_attendance_stats, get_student_overall_percentage, get_subject_wise_attendance


def _resolve_teacher(request, subject=None):
    """Return teacher profile for the current user, or assigned teacher for admin."""
    if hasattr(request.user, 'teacher_profile'):
        return request.user.teacher_profile
    if request.user.is_admin_user and subject:
        assignment = TeacherSubject.objects.filter(subject=subject).select_related('teacher').first()
        if assignment:
            return assignment.teacher
    if request.user.is_admin_user:
        return Teacher.objects.filter(is_active=True).first()
    return None


def _filter_attendance(request, base_qs=None):
    """Apply search filters to attendance queryset."""
    if base_qs is None:
        base_qs = Attendance.objects.select_related(
            'student', 'student__user', 'subject', 'teacher', 'teacher__user'
        )
    form = AttendanceSearchForm(request.GET or None)
    qs = base_qs
    if form.is_valid():
        q = form.cleaned_data.get('q')
        if q:
            qs = qs.filter(
                Q(student__roll_number__icontains=q) |
                Q(student__user__first_name__icontains=q) |
                Q(student__user__last_name__icontains=q)
            )
        if form.cleaned_data.get('subject'):
            qs = qs.filter(subject=form.cleaned_data['subject'])
        if form.cleaned_data.get('student'):
            qs = qs.filter(student=form.cleaned_data['student'])
        if form.cleaned_data.get('date_from'):
            qs = qs.filter(date__gte=form.cleaned_data['date_from'])
        if form.cleaned_data.get('date_to'):
            qs = qs.filter(date__lte=form.cleaned_data['date_to'])
        if form.cleaned_data.get('status'):
            qs = qs.filter(status=form.cleaned_data['status'])
    return qs, form


@login_required
def attendance_list(request):
    user = request.user
    if user.is_student_user:
        qs = Attendance.objects.filter(student=user.student_profile)
    elif user.is_teacher_user:
        teacher = user.teacher_profile
        subject_ids = TeacherSubject.objects.filter(
            teacher=teacher
        ).values_list('subject_id', flat=True)
        qs = Attendance.objects.filter(subject_id__in=subject_ids)
    else:
        qs = Attendance.objects.all()

    qs = qs.select_related('student', 'student__user', 'subject', 'teacher')
    qs, form = _filter_attendance(request, qs)
    paginator = Paginator(qs, settings.PAGINATE_BY)
    page = request.GET.get('page')
    records = paginator.get_page(page)
    return render(request, 'attendance/attendance_list.html', {
        'records': records, 'items': records, 'form': form,
        'title': 'Attendance Records', 'search_form': form,
    })


@teacher_required
def mark_attendance(request):
    """Bulk mark attendance for all students in a subject."""
    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        from subjects.models import Subject
        subject = Subject.objects.filter(pk=subject_id).first()
        teacher = _resolve_teacher(request, subject)
        if not teacher:
            messages.error(request, 'No teacher available to mark attendance.')
            return redirect('attendance:mark_attendance')
        bulk_form = BulkAttendanceForm(teacher, request.POST)
        if bulk_form.is_valid():
            subject = bulk_form.cleaned_data['subject']
            att_date = bulk_form.cleaned_data['date']
            students = Student.objects.filter(
                course=subject.course, is_active=True
            ).select_related('user')
            created = updated = 0
            for student in students:
                status_key = f'status_{student.pk}'
                status = request.POST.get(status_key, 'present')
                remarks = request.POST.get(f'remarks_{student.pk}', '')
                try:
                    record, was_created = Attendance.objects.update_or_create(
                        student=student,
                        subject=subject,
                        date=att_date,
                        defaults={
                            'teacher': teacher,
                            'status': status,
                            'remarks': remarks,
                        },
                    )
                    if was_created:
                        created += 1
                    else:
                        updated += 1
                except ValidationError as e:
                    messages.warning(request, f'{student.roll_number}: {e.messages[0] if e.messages else str(e)}')
            messages.success(
                request,
                f'Attendance saved: {created} created, {updated} updated.',
            )
            return redirect('attendance:attendance_list')
    else:
        teacher = _resolve_teacher(request)
        bulk_form = BulkAttendanceForm(teacher)

    students = []
    selected_subject = None
    att_date = request.GET.get('date', str(date.today()))
    subject_id = request.GET.get('subject')
    if subject_id:
        from subjects.models import Subject
        selected_subject = Subject.objects.filter(pk=subject_id).first()
        if selected_subject:
            students = Student.objects.filter(
                course=selected_subject.course, is_active=True
            ).select_related('user')
            existing = {
                a.student_id: a
                for a in Attendance.objects.filter(
                    subject=selected_subject, date=att_date
                )
            }
            for student in students:
                student.existing_attendance = existing.get(student.pk)

    return render(request, 'attendance/mark_attendance.html', {
        'bulk_form': bulk_form,
        'students': students,
        'selected_subject': selected_subject,
        'att_date': att_date,
    })


@teacher_required
def attendance_create(request):
    teacher = _resolve_teacher(request)
    if not teacher:
        messages.error(request, 'No teacher profile found.')
        return redirect('attendance:attendance_list')
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.teacher = teacher
            try:
                record.save()
                messages.success(request, 'Attendance recorded successfully.')
                return redirect('attendance:attendance_list')
            except ValidationError as e:
                messages.error(request, e.messages[0] if e.messages else str(e))
    else:
        form = AttendanceForm()
        subject_ids = TeacherSubject.objects.filter(
            teacher=teacher
        ).values_list('subject_id', flat=True)
        form.fields['subject'].queryset = form.fields['subject'].queryset.filter(
            id__in=subject_ids
        )
    return render(request, 'attendance/attendance_form.html', {
        'form': form, 'title': 'Add Attendance Record',
        'back_url': 'attendance:attendance_list',
    })


@teacher_required
def attendance_edit(request, pk):
    record = get_object_or_404(Attendance, pk=pk)
    teacher = getattr(request.user, 'teacher_profile', None)
    if not request.user.is_admin_user and (not teacher or record.teacher != teacher):
        messages.error(request, 'You can only edit your own attendance records.')
        return redirect('attendance:attendance_list')
    if request.method == 'POST':
        form = AttendanceForm(request.POST, instance=record)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Attendance updated successfully.')
                return redirect('attendance:attendance_list')
            except ValidationError as e:
                messages.error(request, e.messages[0] if e.messages else str(e))
    else:
        form = AttendanceForm(instance=record)
    return render(request, 'attendance/attendance_form.html', {
        'form': form, 'title': 'Edit Attendance', 'record': record,
        'back_url': 'attendance:attendance_list',
    })


@teacher_required
def attendance_delete(request, pk):
    record = get_object_or_404(Attendance, pk=pk)
    teacher = getattr(request.user, 'teacher_profile', None)
    if not request.user.is_admin_user and (not teacher or record.teacher != teacher):
        messages.error(request, 'You can only delete your own attendance records.')
        return redirect('attendance:attendance_list')
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Attendance record deleted.')
        return redirect('attendance:attendance_list')
    return render(request, 'attendance/attendance_confirm_delete.html', {
        'record': record,
    })


@login_required
def my_attendance(request):
    """Student dashboard view of own attendance."""
    if not request.user.is_student_user:
        return redirect('attendance:attendance_list')
    student = request.user.student_profile
    overall = get_student_overall_percentage(student)
    subject_wise = get_subject_wise_attendance(student)
    records = Attendance.objects.filter(student=student).select_related('subject')[:20]
    return render(request, 'attendance/my_attendance.html', {
        'overall': overall,
        'subject_wise': subject_wise,
        'recent_records': records,
    })
