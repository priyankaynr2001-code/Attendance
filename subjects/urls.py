from django.urls import path
from . import views

app_name = 'subjects'

urlpatterns = [
    path('', views.subject_list, name='subject_list'),
    path('my-subjects/', views.my_subjects, name='my_subjects'),
    path('add/', views.subject_create, name='subject_create'),
    path('<int:pk>/edit/', views.subject_edit, name='subject_edit'),
    path('<int:pk>/delete/', views.subject_delete, name='subject_delete'),
    path('assignments/', views.assignment_list, name='assignment_list'),
    path('assignments/add/', views.assignment_create, name='assignment_create'),
    path('assignments/<int:pk>/delete/', views.assignment_delete, name='assignment_delete'),
]
