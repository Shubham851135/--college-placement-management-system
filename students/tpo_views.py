from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.decorators import tpo_required
from companies.models import Company
from placements.services import best_offer

from .filters import filter_students
from .models import Branch, StudentProfile


@tpo_required
def student_list(request):
    students = filter_students(request.GET)
    paginator = Paginator(students, 25)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'students/student_list.html', {
        'page_obj': page_obj,
        'total': paginator.count,
        'branches': Branch.objects.all(),
        'companies': Company.objects.all(),
        'years': (StudentProfile.objects.order_by('graduation_year')
                  .values_list('graduation_year', flat=True).distinct()),
        'qs': params.urlencode(),
    })


@tpo_required
def student_detail(request, pk):
    student = get_object_or_404(
        StudentProfile.objects.select_related('branch', 'user'), pk=pk)
    applications = student.applications.select_related('drive__company')
    offer = best_offer(student)
    return render(request, 'students/student_detail.html', {
        'student': student, 'applications': applications,
        'best_offer': offer, 'is_placed': offer is not None})


@require_POST
@tpo_required
def student_toggle_active(request, pk):
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=pk)
    user = student.user
    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])
    state = 'activated' if user.is_active else 'deactivated'
    messages.success(request, f'Account for {student.name} {state}.')
    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(next_url)
    return redirect('tpostudents:list')