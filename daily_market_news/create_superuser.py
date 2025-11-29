import os

import django
from django.contrib.auth import get_user_model

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "daily_market_news.settings")
django.setup()

User = get_user_model()

email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "admin@example.com")
first_name = os.environ.get("DJANGO_SUPERUSER_FIRST_NAME", "admin")
last_name = os.environ.get("DJANGO_SUPERUSER_LAST_NAME", "admin")
password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "admin")

if not User.objects.filter(email=email).exists():
    User.objects.create_superuser(
        email=email, first_name=first_name, last_name=last_name, password=password
    )
    print(f"Superuser '{email}' created.")
else:
    print(f"Superuser '{email}' already exists.")
