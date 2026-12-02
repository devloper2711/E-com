import logging
from django.conf import settings
from django.core.mail import send_mail
from dashboard.models import Notification

logger = logging.getLogger(__name__)


def is_email_configured():
    return bool(
        getattr(settings, 'EMAIL_HOST', '')
        and getattr(settings, 'EMAIL_HOST_USER', '')
        and getattr(settings, 'EMAIL_HOST_PASSWORD', '')
    )


def dispatch_notification(
    *,
    audience='customer',
    notification_type='general',
    title='',
    message='',
    recipient=None,
    related_url='',
    send_email=True,
):
    """
    Create a persistent PostgreSQL Notification and attempt SMTP email delivery
    only when real SMTP credentials are configured in environment variables.
    Never pretends an email was sent when credentials are missing.
    """
    email_sent = False
    email_status = 'not_configured'

    if send_email and recipient and recipient.email:
        if is_email_configured():
            try:
                send_mail(
                    subject=title,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recipient.email],
                    fail_silently=False,
                )
                email_sent = True
                email_status = 'sent'
            except Exception as exc:
                logger.warning("Failed to send email notification to %s: %s", recipient.email, exc)
                email_sent = False
                email_status = f"failed: {str(exc)[:35]}"
        else:
            email_status = 'not_configured'
    elif not send_email:
        email_status = 'in_app_only'

    return Notification.objects.create(
        recipient=recipient,
        audience=audience,
        notification_type=notification_type,
        title=title,
        message=message,
        related_url=related_url,
        email_sent=email_sent,
        email_status=email_status,
    )
