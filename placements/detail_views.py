from django.shortcuts import get_object_or_404, render

from .models import Application
from .views import student_with_profile


@student_with_profile
def application_detail(request, profile, pk):
    # student=profile guarantees students can only open their own applications
    application = get_object_or_404(
        Application.objects.select_related('drive__company'), pk=pk, student=profile)
    results = {r.round_id: r for r in application.round_results.all()}
    round_rows = [{'round': r, 'result': results.get(r.id)}
                  for r in application.drive.rounds.all()]
    return render(request, 'placements/application_detail.html', {
        'application': application,
        'round_rows': round_rows,
        'selection': getattr(application, 'selection', None),
    })
