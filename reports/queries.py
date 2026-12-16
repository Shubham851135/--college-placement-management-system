"""Row builders for every report. Each returns (headers, rows)."""
from collections import Counter

from django.db.models import Count, Exists, Max, OuterRef

from dashboard.stats import eligible_student_ids, placed_student_ids, student_rows
from placements.models import Application
from placements.services import offer_expression
from students.filters import filter_students
from students.models import Branch, StudentProfile

SELECTED = Application.Status.SELECTED


def _date(value):
    return value.strftime('%d %b %Y') if value else ''


def _company_filter(queryset, params):
    company = params.get('company') or ''
    if str(company).isdigit():
        queryset = queryset.filter(drive__company_id=company)
    return queryset


def complete_student_records(params):
    """All students, optionally filtered with the same filters as the Students page."""
    offers = dict(Application.objects.filter(status=SELECTED).values('student_id')
                  .annotate(best=Max(offer_expression())).values_list('student_id', 'best'))
    headers = ['Enrollment No', 'Name', 'Email', 'Phone', 'Branch', 'Semester', 'CGPA',
               'Graduation Year', 'Placement Status', 'Best Offer (LPA)', 'Account Active']
    rows = []
    for s in filter_students(params):
        rows.append([
            s.enrollment_no, s.name, s.user.email, s.phone, s.branch.code, s.semester,
            s.cgpa, s.graduation_year, 'Placed' if s.is_placed else 'Not Placed',
            offers.get(s.id), 'Yes' if s.user.is_active else 'No'])
    return headers, rows


def company_applicants(params):
    applications = (Application.objects.select_related('student__branch', 'drive__company')
                    .order_by('drive__company__name', 'drive__job_role', 'student__name'))
    headers = ['Company', 'Job Role', 'Enrollment No', 'Student', 'Branch', 'CGPA',
               'Applied On', 'Status']
    rows = [[a.drive.company.name, a.drive.job_role, a.student.enrollment_no, a.student.name,
             a.student.branch.code, a.student.cgpa, _date(a.applied_at), a.get_status_display()]
            for a in _company_filter(applications, params)]
    return headers, rows


def company_selected(params):
    applications = (Application.objects.filter(status=SELECTED)
                    .select_related('student__branch', 'drive__company', 'selection')
                    .annotate(offer=offer_expression())
                    .order_by('drive__company__name', 'student__name'))
    headers = ['Company', 'Job Role', 'Enrollment No', 'Student', 'Branch', 'CGPA',
               'CTC Offered (LPA)', 'Decided On']
    rows = []
    for a in _company_filter(applications, params):
        selection = getattr(a, 'selection', None)
        rows.append([a.drive.company.name, a.drive.job_role, a.student.enrollment_no,
                     a.student.name, a.student.branch.code, a.student.cgpa, a.offer,
                     _date(selection.decided_at) if selection else ''])
    return headers, rows


def placed_students(params):
    """One row per placed student, showing their best offer."""
    applications = (Application.objects.filter(status=SELECTED)
                    .select_related('student__branch', 'drive__company')
                    .annotate(offer=offer_expression())
                    .order_by('student__name', '-offer'))
    count = Counter(applications.values_list('student_id', flat=True))
    seen, rows = set(), []
    for a in applications:
        if a.student_id in seen:
            continue
        seen.add(a.student_id)
        rows.append([a.student.enrollment_no, a.student.name, a.student.branch.code,
                     a.student.graduation_year, a.student.cgpa, a.drive.company.name,
                     a.drive.job_role, a.offer, count[a.student_id]])
    headers = ['Enrollment No', 'Name', 'Branch', 'Graduation Year', 'CGPA',
               'Company (best offer)', 'Job Role', 'Best Offer (LPA)', 'Total Selections']
    return headers, rows


def unplaced_students(params):
    selected = Application.objects.filter(student=OuterRef('pk'), status=SELECTED)
    students = (StudentProfile.objects.select_related('branch')
                .annotate(is_placed=Exists(selected), application_count=Count('applications'))
                .filter(is_placed=False).order_by('name'))
    headers = ['Enrollment No', 'Name', 'Branch', 'Graduation Year', 'CGPA',
               'Applications Made']
    rows = [[s.enrollment_no, s.name, s.branch.code, s.graduation_year, s.cgpa,
             s.application_count] for s in students]
    return headers, rows


def branchwise_placement(params):
    students = student_rows()
    placed_ids = placed_student_ids()
    eligible_ids = eligible_student_ids(students, placed_ids)

    registered, eligible, placed = Counter(), Counter(), Counter()
    for sid, _cgpa, _year, _branch_id, code in students:
        registered[code] += 1
        if sid in eligible_ids:
            eligible[code] += 1
        if sid in placed_ids:
            placed[code] += 1

    def row(label, reg, elig, plc):
        pct = round(plc / elig * 100, 1) if elig else 0
        return [label, reg, elig, plc, reg - plc, pct]

    rows = [row(f'{b.code} - {b.name}', registered[b.code], eligible[b.code], placed[b.code])
            for b in Branch.objects.all()]
    rows.append(row('TOTAL', sum(registered.values()), sum(eligible.values()),
                    sum(placed.values())))
    headers = ['Branch', 'Registered', 'Eligible', 'Placed', 'Unplaced', 'Placement %']
    return headers, rows