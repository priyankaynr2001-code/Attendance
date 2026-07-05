from functools import wraps
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*roles):
    """Restrict view access to users with specified roles."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.is_superuser or user.role in roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('dashboard:home')
        return wrapper
    return decorator


def admin_required(view_func):
    return role_required('admin')(view_func)


def teacher_required(view_func):
    return role_required('admin', 'teacher')(view_func)


def student_required(view_func):
    return role_required('admin', 'student')(view_func)
