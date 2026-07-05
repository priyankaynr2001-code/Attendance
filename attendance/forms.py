from django import forms
from django.core.exceptions import ValidationError
from .models import Attendance


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'subject', 'date', 'status', 'remarks']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned = super().clean()
        student = cleaned.get('student')
        subject = cleaned.get('subject')
        date = cleaned.get('date')
        if student and subject and date:
            qs = Attendance.objects.filter(
                student=student, subject=subject, date=date
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(
                    'Attendance already exists for this student, subject, and date.'
                )
        return cleaned


class BulkAttendanceForm(forms.Form):
    """Mark attendance for all students in a subject on a given date."""

    subject = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )

    def __init__(self, teacher=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from subjects.models import TeacherSubject, Subject
        if teacher:
            subject_ids = TeacherSubject.objects.filter(
                teacher=teacher
            ).values_list('subject_id', flat=True)
            self.fields['subject'].queryset = Subject.objects.filter(
                id__in=subject_ids, is_active=True
            )
        else:
            self.fields['subject'].queryset = Subject.objects.filter(is_active=True)


class AttendanceSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by roll number or name...',
        }),
    )
    subject = forms.ModelChoiceField(
        queryset=None, required=False,
        empty_label='All Subjects',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    student = forms.ModelChoiceField(
        queryset=None, required=False,
        empty_label='All Students',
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
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'All Status')] + list(Attendance.Status.choices),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from subjects.models import Subject
        from students.models import Student
        self.fields['subject'].queryset = Subject.objects.filter(is_active=True)
        self.fields['student'].queryset = Student.objects.filter(is_active=True)
