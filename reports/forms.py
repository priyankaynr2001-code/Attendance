from django import forms
from courses.models import Course
from students.models import Student
from subjects.models import Subject


class ReportFilterForm(forms.Form):
    REPORT_TYPES = [
        ('student', 'By Student'),
        ('subject', 'By Subject'),
        ('course', 'By Course'),
        ('date_range', 'By Date Range'),
        ('monthly', 'Monthly Attendance'),
    ]

    report_type = forms.ChoiceField(
        choices=REPORT_TYPES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    student = forms.ModelChoiceField(
        queryset=Student.objects.filter(is_active=True),
        required=False, empty_label='Select Student',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.filter(is_active=True),
        required=False, empty_label='Select Subject',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.filter(is_active=True),
        required=False, empty_label='Select Course',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    month = forms.IntegerField(
        required=False, min_value=1, max_value=12,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Month (1-12)'}),
    )
    year = forms.IntegerField(
        required=False, min_value=2020, max_value=2030,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Year'}),
    )

    def clean(self):
        cleaned = super().clean()
        report_type = cleaned.get('report_type')
        if report_type == 'student' and not cleaned.get('student'):
            raise forms.ValidationError('Please select a student.')
        if report_type == 'subject' and not cleaned.get('subject'):
            raise forms.ValidationError('Please select a subject.')
        if report_type == 'course' and not cleaned.get('course'):
            raise forms.ValidationError('Please select a course.')
        if report_type == 'date_range' and not (cleaned.get('date_from') and cleaned.get('date_to')):
            raise forms.ValidationError('Please select both start and end dates.')
        if report_type == 'monthly' and not (cleaned.get('month') and cleaned.get('year')):
            raise forms.ValidationError('Please select month and year.')
        return cleaned
