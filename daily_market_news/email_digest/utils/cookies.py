from django.conf import settings


def set_jwt_cookies(response, refresh_token):
    response.set_cookie(
        "refresh_token",
        refresh_token,
        max_age=7 * 24 * 60 * 60,
        httponly=True,
        secure=False if settings.DEBUG else True,
        samesite="Lax" if settings.DEBUG else "Strict",
    )

    return response
