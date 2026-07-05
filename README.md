# Attendance Management System

A complete web-based **Attendance Management System** built with Django, Bootstrap 5, and PostgreSQL.

## Features

- **Role-Based Access Control** — Admin, Teacher, and Student roles
- **Student & Teacher Management** — Full CRUD with linked user accounts
- **Department, Course & Subject Management**
- **Teacher-Subject Assignment**
- **Attendance Marking** — Bulk mark, edit, delete with duplicate prevention
- **Search & Filters** — By date, subject, student, status
- **Dashboards** — Role-specific statistics and summaries
- **Reports** — By student, subject, course, date range, monthly
- **Export** — PDF and Excel download
- **Responsive UI** — Bootstrap 5 with sidebar navigation

## Technology Stack

| Layer      | Technology                          |
|-----------|--------------------------------------|
| Backend   | Python 3, Django 6, Django REST Framework |
| Database  | PostgreSQL (SQLite for development)  |
| Frontend  | HTML5, CSS3, Bootstrap 5, JavaScript |

## Project Structure

```
attendance_management/
├── accounts/       # Authentication, users, profiles
├── departments/    # Department management
├── courses/        # Course management
├── students/       # Student management
├── teachers/       # Teacher management
├── subjects/       # Subject & teacher assignment
├── attendance/     # Attendance marking & tracking
├── reports/        # Report generation & export
├── dashboard/      # Role-based dashboards
├── config/         # Django settings & URLs
├── templates/      # HTML templates
├── static/         # CSS and static assets
└── media/          # Uploaded files
```

## Installation

### 1. Clone and setup virtual environment

```bash
cd Attendance
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. Environment configuration

```bash
copy .env.example .env
```

Edit `.env` for your database settings:

```env
# For development (SQLite)
DB_ENGINE=sqlite

# For PostgreSQL
DB_ENGINE=postgresql
DB_NAME=attendance_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### 3. PostgreSQL setup (optional)

```sql
CREATE DATABASE attendance_db;
CREATE USER postgres WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE attendance_db TO postgres;
```

### 4. Run migrations

```bash
python manage.py migrate
```

### 5. Load demo data

```bash
python manage.py setup_demo
```

### 6. Run development server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000/**

## Demo Login Credentials

| Role    | Username  | Password    |
|---------|-----------|-------------|
| Admin   | admin     | admin123    |
| Teacher | teacher1  | teacher123  |
| Student | student1  | student123  |

## User Roles

### Admin
- Manage departments, courses, students, teachers, subjects
- Assign teachers to subjects
- View all attendance and generate reports
- Manage system users

### Teacher
- View assigned subjects and student lists
- Mark, edit, and delete attendance
- Search and filter attendance records
- Generate and export reports

### Student
- View personal attendance and percentages
- Subject-wise attendance breakdown
- Update profile

## Security Features

- Django built-in authentication with password hashing
- CSRF protection on all forms
- Role-based access control decorators
- Input validation on forms and models
- SQL injection protection via Django ORM
- Unique constraints on roll numbers and attendance records

## API

Django REST Framework is installed and ready for future API endpoints.

## License

Educational project — free to use for academic purposes.
