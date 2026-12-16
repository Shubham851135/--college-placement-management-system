from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from accounts.decorators import tpo_required
from companies.models import PlacementDrive

from .models import Application


@tpo_required
def drive_applicants(request, pk):
    drive = get_object_or_404(PlacementDrive.objects.select_related('company'), pk=pk)
    applications = drive.applications.select_related('student__branch')

    status = request.GET.get('status', '')
    if status in Application.Status.values:
        applications = applications.filter(status=status)

    paginator = Paginator(applications, 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)
    return render(request, 'placements/drive_applicants.html', {
        'drive': drive, 'page_obj': page_obj, 'total': paginator.count,
        'status': status, 'statuses': Application.Status.choices,
        'qs': params.urlencode()})
