import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from departments.models import Department
from courses.models import Course
from students.models import Student
from teachers.models import Teacher
from subjects.models import Subject, TeacherSubject
from attendance.models import Attendance
from datetime import date, timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Load demo data for Attendance Management System'

    def handle(self, *args, **options):
        self.stdout.write('Creating demo data...')

        # Admin user
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@college.edu',
                'first_name': 'System',
                'last_name': 'Admin',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('Created admin (admin / admin123)'))

        # Department
        dept, _ = Department.objects.get_or_create(
            code='CSE',
            defaults={'name': 'Computer Science', 'description': 'Department of Computer Science'},
        )

        # Course
        course, _ = Course.objects.get_or_create(
            code='MCA',
            defaults={
                'name': 'Master of Computer Applications',
                'department': dept,
                'duration_years': 2,
                'description': 'MCA Program',
            },
        )

        # Teacher
        teacher_user, t_created = User.objects.get_or_create(
            username='teacher1',
            defaults={
                'email': 'teacher@college.edu',
                'first_name': 'Rajesh',
                'last_name': 'Kumar',
                'role': User.Role.TEACHER,
            },
        )
        if t_created:
            teacher_user.set_password('teacher123')
            teacher_user.save()

        teacher, _ = Teacher.objects.get_or_create(
            employee_id='T001',
            defaults={
                'user': teacher_user,
                'department': dept,
                'qualification': 'M.Tech',
            },
        )

        # Students
        students_data = [
            ('student1', 'S001', 'Amit', 'Sharma'),
            ('student2', 'S002', 'Priya', 'Patel'),
            ('student3', 'S003', 'Rahul', 'Singh'),
        ]
        students = []
        for username, roll, first, last in students_data:
            user, s_created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@college.edu',
                    'first_name': first,
                    'last_name': last,
                    'role': User.Role.STUDENT,
                },
            )
            if s_created:
                user.set_password('student123')
                user.save()
            student, _ = Student.objects.get_or_create(
                roll_number=roll,
                defaults={
                    'user': user,
                    'course': course,
                    'department': dept,
                },
            )
            students.append(student)

        # Subjects
        subjects_data = [
            ('Advanced Java', 'MCA101'),
            ('Database Systems', 'MCA102'),
            ('Web Technologies', 'MCA103'),
        ]
        subject_objs = []
        for name, code in subjects_data:
            subj, _ = Subject.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'course': course,
                    'department': dept,
                    'credits': 4,
                    'semester': 1,
                },
            )
            subject_objs.append(subj)

        # Assign teacher to subjects
        for subj in subject_objs:
            TeacherSubject.objects.get_or_create(teacher=teacher, subject=subj)

        # Sample attendance for last 5 days
        today = date.today()
        for i in range(5):
            att_date = today - timedelta(days=i)
            for student in students:
                for subj in subject_objs[:2]:
                    status = 'present' if i % 3 != 0 else 'absent'
                    Attendance.objects.get_or_create(
                        student=student,
                        subject=subj,
                        date=att_date,
                        defaults={
                            'teacher': teacher,
                            'status': status,
                        },
                    )

        self.stdout.write(self.style.SUCCESS('Demo data loaded successfully!'))
        self.stdout.write('Login credentials:')
        self.stdout.write('  Admin:   admin / admin123')
        self.stdout.write('  Teacher: teacher1 / teacher123')
        self.stdout.write('  Student: student1 / student123')
