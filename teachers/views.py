from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings

from accounts.decorators import admin_required
from .forms import TeacherForm
from .models import Teacher


@admin_required
def teacher_list(request):
    query = request.GET.get('q', '')
    teachers = Teacher.objects.select_related('user', 'department')
    if query:
        teachers = teachers.filter(
            Q(employee_id__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__username__icontains=query)
        )
    paginator = Paginator(teachers, settings.PAGINATE_BY)
    page = request.GET.get('page')
    teachers = paginator.get_page(page)
    return render(request, 'teachers/teacher_list.html', {
        'teachers': teachers, 'items': teachers, 'query': query,
        'title': 'Teachers', 'add_url': 'teachers:teacher_create',
    })


@admin_required
def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher created successfully.')
            return redirect('teachers:teacher_list')
    else:
        form = TeacherForm()
    return render(request, 'teachers/teacher_form.html', {
        'form': form, 'title': 'Add Teacher', 'back_url': 'teachers:teacher_list',
    })


@admin_required
def teacher_edit(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher updated successfully.')
            return redirect('teachers:teacher_list')
    else:
        form = TeacherForm(instance=teacher)
    return render(request, 'teachers/teacher_form.html', {
        'form': form, 'title': 'Edit Teacher', 'teacher': teacher,
        'back_url': 'teachers:teacher_list',
    })


@admin_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        user = teacher.user
        teacher.delete()
        user.delete()
        messages.success(request, 'Teacher deleted successfully.')
        return redirect('teachers:teacher_list')
    return render(request, 'teachers/teacher_confirm_delete.html', {'teacher': teacher})
