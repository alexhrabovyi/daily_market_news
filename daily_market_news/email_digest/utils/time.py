from django.utils import timezone


def get_current_ms_timestamp():
    return int(timezone.now().timestamp() * 1000)
