from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ConfirmEmailView,
    CookieTokenObtainPairView,
    CookieTokenRefreshView,
    CryptosInDashboard,
    LogoutView,
    PasswordResetConfirmView,
    RegisterView,
    RequestPasswordResetView,
    ResendEmailConfirmationView,
    RetrieveAllCryptos,
    RetrieveUpdateUserProfile,
    RetriveCrypto5mPrices,
    RetriveCryptoDailyPrices,
)

app_name = "email_digest"

router = DefaultRouter()
router.register(
    r"cryptos-in-dashboard", CryptosInDashboard, basename="cryptos_in_dashboard"
)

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

crypto_patterns = [
    path("get-daily-prices/", RetriveCrypto5mPrices.as_view(), name="get_daily_prices"),
    path(
        "get-yearly-prices/",
        RetriveCryptoDailyPrices.as_view(),
        name="get_yearly_prices",
    ),
    path("get-all-cryptos/", RetrieveAllCryptos.as_view(), name="get_all_cryptos"),
    path("", include(router.urls)),
]

urlpatterns = [
    path("auth/", include(auth_patterns)),
    path("crypto/", include(crypto_patterns)),
    path("user-profile/", RetrieveUpdateUserProfile.as_view(), name="user_profile"),
]
