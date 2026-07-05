from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from accounts.decorators import teacher_required
from .forms import ReportFilterForm
from .utils import generate_summary_report, export_excel, export_pdf


def _build_filters(form):
    cleaned = form.cleaned_data
    filters = {
        'date_from': cleaned.get('date_from'),
        'date_to': cleaned.get('date_to'),
        'month': cleaned.get('month'),
        'year': cleaned.get('year'),
    }
    report_type = cleaned.get('report_type')
    if report_type == 'student':
        filters['student'] = cleaned['student'].pk
    elif report_type == 'subject':
        filters['subject'] = cleaned['subject'].pk
    elif report_type == 'course':
        filters['course'] = cleaned['course'].pk
    return filters, report_type


@login_required
@teacher_required
def report_view(request):
    report_data = None
    if request.method == 'POST':
        form = ReportFilterForm(request.POST)
        if form.is_valid():
            filters, report_type = _build_filters(form)
            export_format = request.POST.get('export')

            if export_format == 'excel':
                return export_excel(filters, title=f'Attendance Report - {report_type}')
            if export_format == 'pdf':
                return export_pdf(filters, title=f'Attendance Report - {report_type}')

            report_data = generate_summary_report(filters)
            report_data['report_type'] = report_type
    else:
        form = ReportFilterForm()

    return render(request, 'reports/report.html', {
        'form': form,
        'report_data': report_data,
    })
