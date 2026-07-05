from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings

from accounts.decorators import admin_required
from .forms import CourseForm
from .models import Course


@admin_required
def course_list(request):
    query = request.GET.get('q', '')
    department_id = request.GET.get('department', '')
    courses = Course.objects.select_related('department')
    if query:
        courses = courses.filter(
            Q(name__icontains=query) | Q(code__icontains=query)
        )
    if department_id:
        courses = courses.filter(department_id=department_id)
    paginator = Paginator(courses, settings.PAGINATE_BY)
    page = request.GET.get('page')
    courses = paginator.get_page(page)
    from departments.models import Department
    return render(request, 'courses/course_list.html', {
        'courses': courses, 'items': courses, 'query': query,
        'title': 'Courses', 'add_url': 'courses:course_create',
        'departments': Department.objects.all(),
        'selected_department': department_id,
    })


@admin_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course created successfully.')
            return redirect('courses:course_list')
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {
        'form': form, 'title': 'Add Course', 'back_url': 'courses:course_list',
    })


@admin_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully.')
            return redirect('courses:course_list')
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {
        'form': form, 'title': 'Edit Course', 'course': course,
        'back_url': 'courses:course_list',
    })


@admin_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted successfully.')
        return redirect('courses:course_list')
    return render(request, 'courses/course_confirm_delete.html', {'course': course})
