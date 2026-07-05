"""Report generation utilities — PDF and Excel export."""

import io
from datetime import datetime

from django.http import HttpResponse
from django.db.models import Count, Q

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

from attendance.models import Attendance
from attendance.utils import get_attendance_stats, PRESENT_STATUSES


def _build_attendance_queryset(filters):
    qs = Attendance.objects.select_related(
        'student', 'student__user', 'subject', 'subject__course', 'teacher'
    )
    if filters.get('student'):
        qs = qs.filter(student_id=filters['student'])
    if filters.get('subject'):
        qs = qs.filter(subject_id=filters['subject'])
    if filters.get('course'):
        qs = qs.filter(subject__course_id=filters['course'])
    if filters.get('date_from'):
        qs = qs.filter(date__gte=filters['date_from'])
    if filters.get('date_to'):
        qs = qs.filter(date__lte=filters['date_to'])
    if filters.get('month') and filters.get('year'):
        qs = qs.filter(date__month=filters['month'], date__year=filters['year'])
    return qs.order_by('date', 'student__roll_number')


def generate_summary_report(filters):
    """Build summary data for reports page."""
    qs = _build_attendance_queryset(filters)
    stats = get_attendance_stats(qs)
    records = qs[:500]
    return {'stats': stats, 'records': records, 'total_count': qs.count()}


def export_excel(filters, title='Attendance Report'):
    qs = _build_attendance_queryset(filters)
    wb = Workbook()
    ws = wb.active
    ws.title = 'Attendance'

    headers = ['Roll No', 'Student Name', 'Subject', 'Course', 'Date', 'Status', 'Teacher', 'Remarks']
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)

    for record in qs:
        ws.append([
            record.student.roll_number,
            record.student.full_name,
            record.subject.name,
            record.subject.course.name,
            str(record.date),
            record.get_status_display(),
            record.teacher.full_name,
            record.remarks,
        ])

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 40)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    response = HttpResponse(
        buffer.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="{title.replace(" ", "_")}.xlsx"'
    return response


def export_pdf(filters, title='Attendance Report'):
    qs = _build_attendance_queryset(filters)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(title, styles['Title']),
        Spacer(1, 12),
    ]

    stats = get_attendance_stats(qs)
    elements.append(Paragraph(
        f"Total: {stats['total']} | Present: {stats['present']} | "
        f"Absent: {stats['absent']} | Late: {stats['late']} | "
        f"Percentage: {stats['percentage']}%",
        styles['Normal'],
    ))
    elements.append(Spacer(1, 12))

    data = [['Roll No', 'Student', 'Subject', 'Date', 'Status']]
    for record in qs[:200]:
        data.append([
            record.student.roll_number,
            record.student.full_name[:20],
            record.subject.code,
            str(record.date),
            record.get_status_display(),
        ])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{title.replace(" ", "_")}.pdf"'
    return response
