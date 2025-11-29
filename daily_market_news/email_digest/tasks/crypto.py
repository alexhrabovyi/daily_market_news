from celery import shared_task

from ..services import fetch_and_create_crypto_models


@shared_task
def fetch_and_create_crypto_models_task():
    fetch_and_create_crypto_models()
