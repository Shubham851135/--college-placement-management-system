from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .decorators import tpo_required
from .forms import TPOCreateForm
from .models import User


@tpo_required
def staff_list(request):
    staff = (User.objects.filter(role=User.Role.TPO)
             .select_related('tpo_profile').order_by('email'))
    return render(request, 'accounts/staff_list.html', {'staff': staff})


@tpo_required
def staff_add(request):
    form = TPOCreateForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.success(request, f'TPO account created for {user.email}.')
        return redirect('staff:list')
    return render(request, 'accounts/staff_form.html', {'form': form})


@require_POST
@tpo_required
def staff_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk, role=User.Role.TPO)
    if user.pk == request.user.pk:
        messages.error(request, 'You cannot deactivate your own account.')
    else:
        user.is_active = not user.is_active
        user.save(update_fields=['is_active'])
        state = 'activated' if user.is_active else 'deactivated'
        messages.success(request, f'Account {user.email} {state}.')
    return redirect('staff:list')