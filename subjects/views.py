from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings

from accounts.decorators import admin_required, teacher_required
from .forms import SubjectForm, TeacherSubjectForm
from .models import Subject, TeacherSubject


@admin_required
def subject_list(request):
    query = request.GET.get('q', '')
    course_id = request.GET.get('course', '')
    subjects = Subject.objects.select_related('course', 'department')
    if query:
        subjects = subjects.filter(
            Q(name__icontains=query) | Q(code__icontains=query)
        )
    if course_id:
        subjects = subjects.filter(course_id=course_id)
    paginator = Paginator(subjects, settings.PAGINATE_BY)
    page = request.GET.get('page')
    subjects = paginator.get_page(page)
    from courses.models import Course
    return render(request, 'subjects/subject_list.html', {
        'subjects': subjects, 'items': subjects, 'query': query,
        'title': 'Subjects', 'add_url': 'subjects:subject_create',
        'courses': Course.objects.filter(is_active=True),
        'selected_course': course_id,
    })


@teacher_required
def my_subjects(request):
    """Teacher view of assigned subjects."""
    teacher = request.user.teacher_profile
    assignments = TeacherSubject.objects.filter(
        teacher=teacher
    ).select_related('subject', 'subject__course')
    return render(request, 'subjects/my_subjects.html', {
        'assignments': assignments,
    })


@admin_required
def subject_create(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject created successfully.')
            return redirect('subjects:subject_list')
    else:
        form = SubjectForm()
    return render(request, 'subjects/subject_form.html', {
        'form': form, 'title': 'Add Subject', 'back_url': 'subjects:subject_list',
    })


@admin_required
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject updated successfully.')
            return redirect('subjects:subject_list')
    else:
        form = SubjectForm(instance=subject)
    return render(request, 'subjects/subject_form.html', {
        'form': form, 'title': 'Edit Subject', 'subject': subject,
        'back_url': 'subjects:subject_list',
    })


@admin_required
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted successfully.')
        return redirect('subjects:subject_list')
    return render(request, 'subjects/subject_confirm_delete.html', {'subject': subject})


@admin_required
def assignment_list(request):
    assignments = TeacherSubject.objects.select_related('teacher', 'subject')
    paginator = Paginator(assignments, settings.PAGINATE_BY)
    page = request.GET.get('page')
    assignments = paginator.get_page(page)
    return render(request, 'subjects/assignment_list.html', {
        'assignments': assignments, 'items': assignments,
        'title': 'Teacher Assignments', 'add_url': 'subjects:assignment_create',
    })


@admin_required
def assignment_create(request):
    if request.method == 'POST':
        form = TeacherSubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher assigned to subject successfully.')
            return redirect('subjects:assignment_list')
    else:
        form = TeacherSubjectForm()
    return render(request, 'subjects/assignment_form.html', {
        'form': form, 'title': 'Assign Teacher to Subject',
        'back_url': 'subjects:assignment_list',
    })


@admin_required
def assignment_delete(request, pk):
    assignment = get_object_or_404(TeacherSubject, pk=pk)
    if request.method == 'POST':
        assignment.delete()
        messages.success(request, 'Assignment removed successfully.')
        return redirect('subjects:assignment_list')
    return render(request, 'subjects/assignment_confirm_delete.html', {
        'assignment': assignment,
    })
