from django.contrib import admin

from ..models import EmailConfirmationToken, PasswordResetToken

admin.site.register([EmailConfirmationToken, PasswordResetToken])
