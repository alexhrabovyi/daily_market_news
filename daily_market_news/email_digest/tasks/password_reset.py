from datetime import timedelta

from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone

from ..models import PasswordResetToken
from ..utils.emails import send_password_reset_email

User = get_user_model()


@shared_task
def send_password_reset_email_task(user_id):
    user = User.objects.get(pk=user_id)

    send_password_reset_email(user)


@shared_task
def delete_expired_password_reset_tokens():
    cutoff = timezone.now() - timedelta(days=7)

    deleted_count, _ = PasswordResetToken.objects.filter(created_at__lt=cutoff).delete()

    return f"Deleted {deleted_count} expired password reset tokens"
