from datetime import date

from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string


def send_email(
    user,
    template_name,
    subject,
    context,
):
    context["brand_name"] = settings.BRAND_NAME
    context["support_email"] = settings.SUPPORT_EMAIL
    context["current_year"] = date.today().year

    html_message = render_to_string(template_name, context)

    email = EmailMessage(
        subject=subject,
        body=html_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    email.content_subtype = "html"
    email.send()


def send_confirmation_email(user):
    from ..utils import build_frontend_url, create_confirmation_token

    token = create_confirmation_token(user).token
    url = build_frontend_url(f"/confirm-email?token={token}")
    context = {"user": user, "confirm_url": url}
    subject = "Confirm your email"

    send_email(
        user=user,
        template_name="email_digest/email_templates/confirm_email.djhtml",
        subject=subject,
        context=context,
    )


def send_password_reset_email(user):
    from ..utils import build_frontend_url, create_password_reset_token

    reset_token_instance = create_password_reset_token(user)
    url = build_frontend_url(f"/reset-password?token={reset_token_instance.token}")

    context = {"user": user, "reset_url": url}
    subject = "Password Reset Request"

    send_email(
        user=user,
        template_name="email_digest/email_templates/reset_password.djhtml",
        subject=subject,
        context=context,
    )
