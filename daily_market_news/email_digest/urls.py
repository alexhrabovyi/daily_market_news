from django.urls import include, path

from .views import (
    ConfirmEmailView,
    CookieTokenObtainPairView,
    CookieTokenRefreshView,
    LogoutView,
    PasswordResetConfirmView,
    RegisterView,
    RequestPasswordResetView,
    ResendEmailConfirmationView,
    RetrieveUpdateUserProfile,
)

app_name = "email_digest"

auth_patterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("confirm-email/", ConfirmEmailView.as_view(), name="confirm_email"),
    path(
        "resend-confirm-email/",
        ResendEmailConfirmationView.as_view(),
        name="resend_confirm_email",
    ),
    path("login/", CookieTokenObtainPairView.as_view(), name="login"),
    path("refresh/", CookieTokenRefreshView.as_view(), name="refresh_token"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path(
        "request-password-reset/",
        RequestPasswordResetView.as_view(),
        name="request_password_reset",
    ),
    path(
        "confirm-password-reset/",
        PasswordResetConfirmView.as_view(),
        name="confirm",
    ),
]

urlpatterns = [
    path("auth/", include(auth_patterns)),
    path("user-profile/", RetrieveUpdateUserProfile.as_view(), name="user_profile"),
]
