from django.conf import settings


def build_frontend_url(path):
    base = getattr(settings, "FRONTEND_URL", "http://localhost:3000")
    return base.rstrip("/") + path
