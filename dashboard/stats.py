"""Dashboard statistics. Every number is calculated from the database on each request."""
import calendar
from collections import Counter
from datetime import datetime

from django.db.models import Count
from django.utils import timezone

from companies.models import PlacementDrive
from placements.models import Application, SelectionRecord
from students.models import Branch, StudentProfile


def student_rows():
    """(id, cgpa, graduation_year, branch_id, branch_code) for every registered student."""
    return list(StudentProfile.objects.values_list(
        'id', 'cgpa', 'graduation_year', 'branch_id', 'branch__code'))


def placed_student_ids():
    """A student counts as placed once, however many companies selected them."""
    return set(Application.objects.filter(status=Application.Status.SELECTED)
               .values_list('student_id', flat=True))


def eligible_student_ids(students, placed_ids):
    """Eligible = meets the criteria (CGPA, branch, batch) of at least one drive.
    A placed student always counts as eligible."""
    criteria = [(d.min_cgpa, d.graduation_year, {b.id for b in d.eligible_branches.all()})
                for d in PlacementDrive.objects.prefetch_related('eligible_branches')]
    eligible = set(placed_ids)
    for sid, cgpa, year, branch_id, _code in students:
        if sid in eligible:
            continue
        if any(cgpa >= min_cgpa and year == drive_year and branch_id in branch_ids
               for min_cgpa, drive_year, branch_ids in criteria):
            eligible.add(sid)
    return eligible


def _last_12_months():
    today = timezone.localdate()
    year, month = today.year, today.month
    months = []
    for _ in range(12):
        months.append((year, month))
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    return list(reversed(months))


def _month_counts(datetimes):
    return Counter((dt.year, dt.month) for dt in map(timezone.localtime, datetimes))


def get_dashboard_stats():
    students = student_rows()
    placed_ids = placed_student_ids()
    eligible_ids = eligible_student_ids(students, placed_ids)

    participating = (Application.objects.exclude(status=Application.Status.WITHDRAWN)
                     .values('student').distinct().count())

    total = len(students)
    placed = len(placed_ids)
    eligible = len(eligible_ids)
    percentage = round(placed / eligible * 100, 1) if eligible else 0

    # Branch-wise
    branch_codes = list(Branch.objects.values_list('code', flat=True))
    branch_total = Counter(s[4] for s in students)
    branch_placed = Counter(s[4] for s in students if s[0] in placed_ids)

    # Company-wise (distinct students selected per company)
    company_rows = list(
        Application.objects.filter(status=Application.Status.SELECTED)
        .values('drive__company__name')
        .annotate(n=Count('student', distinct=True))
        .order_by('-n', 'drive__company__name'))

    # Year-wise
    years = sorted({s[2] for s in students})
    year_total = Counter(s[2] for s in students)
    year_placed = Counter(s[2] for s in students if s[0] in placed_ids)

    # Monthly activity (last 12 months)
    months = _last_12_months()
    start = timezone.make_aware(datetime(months[0][0], months[0][1], 1))
    applications_by_month = _month_counts(
        Application.objects.filter(applied_at__gte=start).values_list('applied_at', flat=True))
    selections_by_month = _month_counts(
        SelectionRecord.objects.filter(status=SelectionRecord.Decision.SELECTED,
                                       decided_at__gte=start)
        .values_list('decided_at', flat=True))

    return {
        'cards': {
            'total_students': total,
            'eligible_students': eligible,
            'placed_students': placed,
            'unplaced_students': total - placed,
            'participating_students': participating,
            'companies_visited': PlacementDrive.objects.values('company').distinct().count(),
            'total_drives': PlacementDrive.objects.count(),
            'placement_percentage': percentage,
        },
        'charts': {
            'split': {'labels': ['Placed', 'Unplaced'], 'data': [placed, total - placed]},
            'branch': {
                'labels': branch_codes,
                'registered': [branch_total[c] for c in branch_codes],
                'placed': [branch_placed[c] for c in branch_codes],
            },
            'company': {
                'labels': [r['drive__company__name'] for r in company_rows],
                'selected': [r['n'] for r in company_rows],
            },
            'year': {
                'labels': [str(y) for y in years],
                'registered': [year_total[y] for y in years],
                'placed': [year_placed[y] for y in years],
            },
            'monthly': {
                'labels': [f'{calendar.month_abbr[m]} {y}' for y, m in months],
                'applications': [applications_by_month[k] for k in months],
                'selections': [selections_by_month[k] for k in months],
            },
        },
    }
