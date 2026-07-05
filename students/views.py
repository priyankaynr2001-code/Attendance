from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings

from accounts.decorators import admin_required, teacher_required
from .forms import StudentForm
from .models import Student


@admin_required
def student_list(request):
    query = request.GET.get('q', '')
    course_id = request.GET.get('course', '')
    students = Student.objects.select_related('user', 'course', 'department')
    if query:
        students = students.filter(
            Q(roll_number__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__username__icontains=query)
        )
    if course_id:
        students = students.filter(course_id=course_id)
    paginator = Paginator(students, settings.PAGINATE_BY)
    page = request.GET.get('page')
    students = paginator.get_page(page)
    from courses.models import Course
    return render(request, 'students/student_list.html', {
        'students': students, 'items': students, 'query': query,
        'title': 'Students', 'add_url': 'students:student_create',
        'courses': Course.objects.filter(is_active=True),
        'selected_course': course_id,
    })


@teacher_required
def student_list_teacher(request):
    """Teachers can view students enrolled in their assigned subject courses."""
    from subjects.models import TeacherSubject
    teacher = request.user.teacher_profile
    subject_ids = TeacherSubject.objects.filter(
        teacher=teacher
    ).values_list('subject_id', flat=True)
    from subjects.models import Subject
    course_ids = Subject.objects.filter(
        id__in=subject_ids
    ).values_list('course_id', flat=True).distinct()
    students = Student.objects.filter(
        course_id__in=course_ids, is_active=True
    ).select_related('user', 'course', 'department')
    query = request.GET.get('q', '')
    if query:
        students = students.filter(
            Q(roll_number__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query)
        )
    paginator = Paginator(students, settings.PAGINATE_BY)
    page = request.GET.get('page')
    students = paginator.get_page(page)
    return render(request, 'students/student_list.html', {
        'students': students, 'items': students, 'query': query,
        'title': 'Students', 'teacher_view': True,
    })


@admin_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student created successfully.')
            return redirect('students:student_list')
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {
        'form': form, 'title': 'Add Student', 'back_url': 'students:student_list',
    })


@admin_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('students:student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html', {
        'form': form, 'title': 'Edit Student', 'student': student,
        'back_url': 'students:student_list',
    })


@admin_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        user = student.user
        student.delete()
        user.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('students:student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.user.is_student_user and request.user.student_profile != student:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:home')
    return render(request, 'students/student_detail.html', {'student': student})
