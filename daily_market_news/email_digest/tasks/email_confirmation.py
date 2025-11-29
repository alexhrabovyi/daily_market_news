from datetime import timedelta

from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone

from ..models import EmailConfirmationToken
from ..utils.emails import send_confirmation_email

User = get_user_model()


@shared_task
def send_confirmation_email_task(user_id):
    user = User.objects.get(pk=user_id)

    send_confirmation_email(user)


@shared_task
def delete_expired_email_confirmation_tokens():
    cutoff = timezone.now() - timedelta(days=7)

    deleted_count, _ = EmailConfirmationToken.objects.filter(
        created_at__lt=cutoff
    ).delete()

    print(f"Deleted {deleted_count} expired email confirmation tokens")
