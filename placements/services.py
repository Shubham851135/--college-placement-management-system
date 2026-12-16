"""Business rules for applications and placement. All eligibility logic lives here."""
from django.db import IntegrityError, transaction
from django.db.models import DecimalField, Max
from django.db.models.functions import Coalesce
from django.utils import timezone

from .models import Application


def offer_expression():
    """The CTC a student was actually offered: the TPO's figure, else the drive's CTC."""
    return Coalesce('selection__ctc_offered', 'drive__ctc',
                    output_field=DecimalField(max_digits=6, decimal_places=2))


def best_offer(profile):
    """Highest offered CTC among the student's selections, or None if not placed."""
    return (Application.objects
            .filter(student=profile, status=Application.Status.SELECTED)
            .aggregate(best=Max(offer_expression()))['best'])


def check_eligibility(profile, drive, offer):
    """Returns (is_eligible, reasons). `offer` is the student's best_offer()."""
    reasons = []
    if profile.cgpa < drive.min_cgpa:
        reasons.append(f'Minimum CGPA required is {drive.min_cgpa}; yours is {profile.cgpa}.')
    if profile.branch_id not in {b.id for b in drive.eligible_branches.all()}:
        reasons.append('Your branch is not eligible for this drive.')
    if profile.graduation_year != drive.graduation_year:
        reasons.append(f'This drive is for the {drive.graduation_year} batch.')
    if offer is not None and drive.ctc <= offer:
        reasons.append(f'You are already placed at {offer} LPA. '
                       'You can apply only to drives offering a higher package.')
    return (not reasons), reasons


def apply_to_drive(profile, drive):
    """Returns (success, message). Enforces every application rule."""
    if drive.deadline < timezone.localdate():
        return False, 'The application deadline for this drive has passed.'
    if Application.objects.filter(student=profile, drive=drive).exists():
        return False, 'You have already applied to this drive.'
    eligible, reasons = check_eligibility(profile, drive, best_offer(profile))
    if not eligible:
        return False, ' '.join(reasons)
    try:
        with transaction.atomic():
            Application.objects.create(student=profile, drive=drive, is_eligible=True)
    except IntegrityError:
        return False, 'You have already applied to this drive.'
    return True, f'You have applied to {drive.company.name}.'
