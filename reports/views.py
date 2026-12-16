from django.http import Http404
from django.shortcuts import render

from accounts.decorators import tpo_required
from companies.models import Company

from . import queries
from .exports import export_response

# slug -> (file name, row builder)
REPORTS = {
    'students': ('student-records', queries.complete_student_records),
    'applicants': ('company-wise-applicants', queries.company_applicants),
    'selected': ('company-wise-selected', queries.company_selected),
    'placed': ('placed-students', queries.placed_students),
    'unplaced': ('unplaced-students', queries.unplaced_students),
    'branchwise': ('branch-wise-placement', queries.branchwise_placement),
}


@tpo_required
def report_index(request):
    return render(request, 'reports/index.html', {'companies': Company.objects.all()})


@tpo_required
def download(request, slug):
    if slug not in REPORTS:
        raise Http404('Unknown report')
    base_name, builder = REPORTS[slug]
    headers, rows = builder(request.GET)
    fmt = 'xlsx' if request.GET.get('format') == 'xlsx' else 'csv'
    return export_response(base_name, headers, rows, fmt)
