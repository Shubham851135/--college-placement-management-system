from django.http import JsonResponse
from django.shortcuts import render

from accounts.decorators import tpo_required

from .stats import get_dashboard_stats


@tpo_required
def tpo_home(request):
    return render(request, 'dashboard/tpo_home.html', {'stats': get_dashboard_stats()})


@tpo_required
def chart_data(request):
    return JsonResponse(get_dashboard_stats())