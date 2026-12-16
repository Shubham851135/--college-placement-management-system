from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.decorators import student_required
from accounts.views import role_home
from companies.models import PlacementDrive
from notifications.emails import send_notification
from placements.models import Application
from placements.services import best_offer, check_eligibility

from .forms import StudentProfileForm, StudentRegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect(role_home(request.user))

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            send_notification(
                user.email,
                'Welcome to PlacementHub',
                f'Hi {user.student_profile.name},\n\n'
                f'Your PlacementHub account is ready. You can now log in with {user.email}.\n\n'
                'Training & Placement Cell',
            )
            messages.success(request, 'Registration successful. You can log in now.')
            return redirect('accounts:login')
    else:
        form = StudentRegistrationForm()
    return render(request, 'students/register.html', {'form': form})


@student_required
def student_home(request):
    profile = getattr(request.user, 'student_profile', None)
    context = {'profile': profile, 'placement_status': 'Not Placed'}

    if profile is not None:
        offer = best_offer(profile)
        applied_ids = set(Application.objects.filter(student=profile)
                          .values_list('drive_id', flat=True))
        open_drives = (PlacementDrive.objects.filter(deadline__gte=timezone.localdate())
                       .select_related('company').prefetch_related('eligible_branches')
                       .order_by('drive_date'))
        context.update({
            'placement_status': 'Placed' if offer is not None else 'Not Placed',
            'best_offer': offer,
            'upcoming': [d for d in open_drives
                         if d.id not in applied_ids
                         and check_eligibility(profile, d, offer)[0]][:5],
            'recent_applications': (Application.objects.filter(student=profile)
                                    .select_related('drive__company')[:5]),
        })
    return render(request, 'students/home.html', context)


@student_required
def profile(request):
    profile = getattr(request.user, 'student_profile', None)
    if profile is None:
        messages.error(request, 'No student profile is linked to this account.')
        return redirect('students:home')

    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('students:profile')
    else:
        form = StudentProfileForm(instance=profile)
    return render(request, 'students/profile.html', {'form': form, 'profile': profile})