from decimal import Decimal, InvalidOperation

from django.db.models import Exists, OuterRef

from placements.models import Application
from .models import StudentProfile


def _decimal(value):
    try:
        number = Decimal((value or '').strip())
    except InvalidOperation:
        return None
    return number if number.is_finite() else None


def filter_students(params):
    """Student queryset filtered by name, enrollment, branch, CGPA, placement status,
    company applied to, and graduation year. `params` is request.GET (or any dict)."""
    selected = Application.objects.filter(student=OuterRef('pk'),
                                          status=Application.Status.SELECTED)
    students = (StudentProfile.objects.select_related('branch', 'user')
                .annotate(is_placed=Exists(selected)))

    name = (params.get('name') or '').strip()
    enrollment = (params.get('enrollment') or '').strip()
    branch = params.get('branch') or ''
    year = params.get('year') or ''
    company = params.get('company') or ''
    status = params.get('status') or ''
    min_cgpa = _decimal(params.get('min_cgpa'))
    max_cgpa = _decimal(params.get('max_cgpa'))

    if name:
        students = students.filter(name__icontains=name)
    if enrollment:
        students = students.filter(enrollment_no__icontains=enrollment)
    if str(branch).isdigit():
        students = students.filter(branch_id=branch)
    if str(year).isdigit():
        students = students.filter(graduation_year=year)
    if min_cgpa is not None:
        students = students.filter(cgpa__gte=min_cgpa)
    if max_cgpa is not None:
        students = students.filter(cgpa__lte=max_cgpa)
    if str(company).isdigit():
        applied = Application.objects.filter(student=OuterRef('pk'), drive__company_id=company)
        students = students.filter(Exists(applied))
    if status == 'placed':
        students = students.filter(is_placed=True)
    elif status == 'unplaced':
        students = students.filter(is_placed=False)
    return students