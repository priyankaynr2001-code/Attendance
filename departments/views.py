from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings

from accounts.decorators import admin_required
from .forms import DepartmentForm
from .models import Department


@admin_required
def department_list(request):
    query = request.GET.get('q', '')
    departments = Department.objects.all()
    if query:
        departments = departments.filter(
            Q(name__icontains=query) | Q(code__icontains=query)
        )
    paginator = Paginator(departments, settings.PAGINATE_BY)
    page = request.GET.get('page')
    departments = paginator.get_page(page)
    return render(request, 'departments/department_list.html', {
        'departments': departments, 'items': departments,
        'title': 'Departments', 'query': query,
        'add_url': 'departments:department_create',
    })


@admin_required
def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department created successfully.')
            return redirect('departments:department_list')
    else:
        form = DepartmentForm()
    return render(request, 'departments/department_form.html', {
        'form': form, 'title': 'Add Department',
        'back_url': 'departments:department_list',
    })


@admin_required
def department_edit(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated successfully.')
            return redirect('departments:department_list')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'departments/department_form.html', {
        'form': form, 'title': 'Edit Department', 'department': department,
        'back_url': 'departments:department_list',
    })


@admin_required
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        messages.success(request, 'Department deleted successfully.')
        return redirect('departments:department_list')
    return render(request, 'departments/department_confirm_delete.html', {
        'department': department,
    })
