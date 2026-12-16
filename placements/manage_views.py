from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import tpo_required
from notifications.emails import send_notification

from .manage_forms import PROGRESS_STATUSES, DecisionForm, RoundResultsForm, StatusForm
from .models import Application, RoundResult, SelectionRecord

Status = Application.Status
Decision = SelectionRecord.Decision


def _notify(application, subject, body):
    send_notification(
        application.student.user.email, subject,
        f'Hi {application.student.name},\n\n{body}\n\nTraining & Placement Cell')


@tpo_required
def manage_application(request, pk):
    application = get_object_or_404(
        Application.objects.select_related('student__branch', 'student__user',
                                           'drive__company'), pk=pk)
    drive = application.drive
    company = drive.company.name
    rounds = list(drive.rounds.all())
    existing = {r.round_id: r for r in application.round_results.all()}
    selection = getattr(application, 'selection', None)
    locked = application.status == Status.WITHDRAWN

    status_form = StatusForm(initial={
        'status': application.status if application.status in PROGRESS_STATUSES else None})
    rounds_form = RoundResultsForm(rounds, existing)
    decision_form = DecisionForm(initial={
        'decision': selection.status if selection else '',
        'ctc_offered': selection.ctc_offered if selection and selection.ctc_offered else drive.ctc})

    if request.method == 'POST':
        if locked:
            messages.error(request, 'The student withdrew this application. It cannot be changed.')
            return redirect('tpoapps:detail', pk=application.pk)

        action = request.POST.get('action')

        if action == 'status':
            status_form = StatusForm(request.POST)
            if status_form.is_valid():
                with transaction.atomic():
                    application.status = status_form.cleaned_data['status']
                    application.save(update_fields=['status'])
                    if selection and selection.status != Decision.WAITING:
                        selection.delete()  # reopening a decided application
                _notify(application, f'Application update: {company}',
                        f'Your application for {drive.job_role} at {company} is now: '
                        f'{application.get_status_display()}.')
                messages.success(request, 'Status updated.')
                return redirect('tpoapps:detail', pk=application.pk)

        elif action == 'rounds':
            rounds_form = RoundResultsForm(rounds, existing, request.POST)
            if rounds_form.is_valid():
                data = rounds_form.cleaned_data
                with transaction.atomic():
                    for r in rounds:
                        RoundResult.objects.update_or_create(
                            application=application, round=r,
                            defaults={'result': data[f'result_{r.id}'],
                                      'remarks': data[f'remarks_{r.id}']})
                messages.success(request, 'Round results saved.')
                return redirect('tpoapps:detail', pk=application.pk)

        elif action == 'decision':
            decision_form = DecisionForm(request.POST)
            if decision_form.is_valid():
                decision = decision_form.cleaned_data['decision']
                ctc = None
                if decision == Decision.SELECTED:
                    ctc = decision_form.cleaned_data['ctc_offered'] or drive.ctc
                with transaction.atomic():
                    SelectionRecord.objects.update_or_create(
                        application=application,
                        defaults={'status': decision, 'ctc_offered': ctc,
                                  'decided_by': request.user})
                    if decision == Decision.SELECTED:
                        application.status = Status.SELECTED
                    elif decision == Decision.REJECTED:
                        application.status = Status.REJECTED
                    elif application.status in (Status.SELECTED, Status.REJECTED):
                        application.status = Status.SHORTLISTED  # waiting keeps it in process
                    application.save(update_fields=['status'])

                if decision == Decision.SELECTED:
                    body = (f'Congratulations! You have been selected by {company} for '
                            f'{drive.job_role} with a package of {ctc} LPA.')
                elif decision == Decision.REJECTED:
                    body = (f'Thank you for taking part in the {company} drive. '
                            'Unfortunately you were not selected this time.')
                else:
                    body = f'You have been placed on the waiting list for {company}.'
                _notify(application, f'Selection update: {company}', body)
                messages.success(request, 'Final decision saved.')
                return redirect('tpoapps:detail', pk=application.pk)

    history = (application.student.applications.select_related('drive__company')
               .exclude(pk=application.pk))
    return render(request, 'placements/manage_application.html', {
        'application': application, 'drive': drive, 'selection': selection,
        'locked': locked, 'has_rounds': bool(rounds), 'history': history,
        'status_form': status_form, 'rounds_form': rounds_form,
        'decision_form': decision_form})
