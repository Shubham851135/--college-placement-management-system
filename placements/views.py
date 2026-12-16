from decimal import Decimal, InvalidOperation
from functools import wraps

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import student_required
from companies.models import PlacementDrive
from notifications.emails import send_notification

from .models import Application
from .services import apply_to_drive, best_offer, check_eligibility


def student_with_profile(view):
    """Student-only view that also receives the student's profile as its second argument."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        profile = getattr(request.user, 'student_profile', None)
        if profile is None:
            messages.error(request, 'No student profile is linked to this account.')
            return redirect('students:home')
        return view(request, profile, *args, **kwargs)
    return student_required(wrapper)


@student_with_profile
def drive_list(request, profile):
    drives = PlacementDrive.objects.select_related('company').prefetch_related('eligible_branches')

    q = request.GET.get('q', '').strip()
    show = request.GET.get('show', 'open')
    min_ctc = request.GET.get('min_ctc', '').strip()

    if q:
        drives = drives.filter(Q(company__name__icontains=q) | Q(job_role__icontains=q)
                               | Q(location__icontains=q))
    if min_ctc:
        try:
            value = Decimal(min_ctc)
            if not value.is_finite():
                raise InvalidOperation
            drives = drives.filter(ctc__gte=value)
        except InvalidOperation:
            messages.error(request, 'Enter the minimum salary as a number, for example 6.5')
    if show != 'all':
        drives = drives.filter(deadline__gte=timezone.localdate())

    paginator = Paginator(drives.order_by('deadline'), 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    offer = best_offer(profile)
    applied = {a.drive_id: a for a in Application.objects.filter(student=profile)}
    rows = []
    for drive in page_obj:
        eligible, _ = check_eligibility(profile, drive, offer)
        rows.append({'drive': drive, 'eligible': eligible, 'application': applied.get(drive.id)})

    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'placements/drive_list.html', {
        'rows': rows, 'page_obj': page_obj, 'total': paginator.count,
        'q': q, 'show': show, 'min_ctc': min_ctc, 'qs': params.urlencode()})


@student_with_profile
def drive_detail(request, profile, pk):
    drive = get_object_or_404(
        PlacementDrive.objects.select_related('company')
        .prefetch_related('eligible_branches', 'rounds'), pk=pk)
    application = Application.objects.filter(student=profile, drive=drive).first()
    eligible, reasons = check_eligibility(profile, drive, best_offer(profile))
    return render(request, 'placements/drive_detail.html', {
        'drive': drive, 'application': application,
        'eligible': eligible, 'reasons': reasons})


@require_POST
@student_with_profile
def drive_apply(request, profile, pk):
    drive = get_object_or_404(PlacementDrive.objects.select_related('company'), pk=pk)
    success, message = apply_to_drive(profile, drive)
    if success:
        messages.success(request, message)
        send_notification(
            request.user.email,
            f'Application received: {drive.company.name}',
            f'Hi {profile.name},\n\n'
            f'We have received your application for {drive.job_role} at {drive.company.name}. '
            f'The drive is on {drive.drive_date:%d %b %Y}. '
            'You can track your application status on PlacementHub.\n\n'
            'Training & Placement Cell')
    else:
        messages.error(request, message)
    return redirect('placements:drive_detail', pk=drive.pk)


@student_with_profile
def my_applications(request, profile):
    applications = (Application.objects.filter(student=profile)
                    .select_related('drive__company'))
    return render(request, 'placements/my_applications.html', {'applications': applications})


@require_POST
@student_with_profile
def application_withdraw(request, profile, pk):
    application = get_object_or_404(Application, pk=pk, student=profile)
    if application.can_withdraw:
        application.status = Application.Status.WITHDRAWN
        application.save(update_fields=['status'])
        messages.success(request, 'Application withdrawn.')
    else:
        messages.error(request, 'This application can no longer be withdrawn.')
    return redirect('placements:my_applications')
