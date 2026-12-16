import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import EmailLog

logger = logging.getLogger(__name__)


def send_notification(to, subject, message):
    """Send an email and record the result. Never raises, so a mail problem can't break a page."""
    try:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [to], fail_silently=False)
        EmailLog.objects.create(to=to, subject=subject, success=True)
        return True
    except Exception as exc:
        logger.exception('Email to %s failed', to)
        EmailLog.objects.create(to=to, subject=subject, success=False, error=str(exc))
        return False