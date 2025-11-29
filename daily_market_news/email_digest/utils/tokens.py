import uuid
from datetime import timedelta

from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils import timezone

from ..models import EmailConfirmationToken, PasswordResetToken


def create_confirmation_token(user):
    return EmailConfirmationToken.objects.create(
        user=user,
        token=uuid.uuid4().hex,
        expires_at=timezone.now() + timedelta(days=3),
    )


def create_password_reset_token(user):
    token = PasswordResetTokenGenerator().make_token(user)

    return PasswordResetToken.objects.create(user=user, token=token)
