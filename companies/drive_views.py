from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import tpo_required

from .drive_forms import DriveForm, RoundFormSet
from .models import PlacementDrive


@tpo_required
def drive_list(request):
    drives = (PlacementDrive.objects.select_related('company')
              .annotate(applicant_count=Count('applications'))
              .order_by('-drive_date', '-pk'))
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    today = timezone.localdate()

    if q:
        drives = drives.filter(Q(company__name__icontains=q) | Q(job_role__icontains=q))
    if status == 'open':
        drives = drives.filter(deadline__gte=today)
    elif status == 'closed':
        drives = drives.filter(deadline__lt=today)

    paginator = Paginator(drives, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'companies/drive_list.html', {
        'page_obj': page_obj, 'total': paginator.count,
        'q': q, 'status': status, 'qs': params.urlencode()})


def _drive_form_view(request, drive, title):
    form = DriveForm(request.POST or None, instance=drive)
    formset = RoundFormSet(request.POST or None, instance=drive, prefix='rounds')

    if request.method == 'POST':
        form_ok = form.is_valid()
        formset_ok = formset.is_valid()
        if form_ok and formset_ok:
            with transaction.atomic():
                saved = form.save(commit=False)
                if saved.created_by_id is None:
                    saved.created_by = request.user
                saved.save()
                form.save_m2m()
                formset.instance = saved
                formset.save()
            messages.success(request, 'Placement drive saved.')
            return redirect('drives:detail', pk=saved.pk)

    return render(request, 'companies/drive_form.html',
                  {'form': form, 'formset': formset, 'title': title})


@tpo_required
def drive_add(request):
    return _drive_form_view(request, None, 'Add placement drive')


@tpo_required
def drive_edit(request, pk):
    drive = get_object_or_404(PlacementDrive, pk=pk)
    return _drive_form_view(request, drive, 'Edit placement drive')


@tpo_required
def drive_detail(request, pk):
    drive = get_object_or_404(
        PlacementDrive.objects.select_related('company')
        .prefetch_related('eligible_branches', 'rounds'), pk=pk)
    return render(request, 'companies/drive_detail.html', {
        'drive': drive, 'applicant_count': drive.applications.count()})


@tpo_required
def drive_delete(request, pk):
    drive = get_object_or_404(PlacementDrive.objects.select_related('company'), pk=pk)
    if request.method == 'POST':
        try:
            drive.delete()
        except ProtectedError:
            messages.error(request, 'Students have applied to this drive, so it cannot be deleted.')
            return redirect('drives:detail', pk=drive.pk)
        messages.success(request, 'Placement drive deleted.')
        return redirect('drives:list')
    return render(request, 'companies/drive_confirm_delete.html', {'drive': drive})
