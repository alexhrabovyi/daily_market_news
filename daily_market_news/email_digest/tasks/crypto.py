from celery import group, shared_task

from ..services import (
    create_crypto_price_5m_models,
    create_crypto_price_daily_models,
    delete_old_crypto_price_5m_models,
    fetch_5m_prices,
    fetch_and_create_crypto_models,
    fetch_daily_prices,
)


@shared_task
def fetch_and_create_crypto_models_task():
    fetch_and_create_crypto_models()


@shared_task(bind=True, rate_limit="30/m", max_retries=5, default_retry_delay=60)
def sync_crypto_5m_prices(self, crypto_id):
    try:
        from ..models import Crypto

        crypto = Crypto.objects.get(id=crypto_id)

        prices = fetch_5m_prices(crypto.external_id)
        create_crypto_price_5m_models(crypto, prices)

    except Exception as exc:
        raise self.retry(exc=exc)


@shared_task
def sync_all_cryptos_5m_prices():
    from ..models import Crypto

    job = group(sync_crypto_5m_prices.s(crypto.id) for crypto in Crypto.objects.all())
    job.apply_async()


@shared_task
def delete_old_crypto_price_5m_models_task():
    delete_old_crypto_price_5m_models()


@shared_task(bind=True, rate_limit="30/m", max_retries=5, default_retry_delay=60)
def sync_crypto_daily_prices(self, crypto_id):
    try:
        from ..models import Crypto

        crypto = Crypto.objects.get(id=crypto_id)

        prices = fetch_daily_prices(crypto.external_id)
        create_crypto_price_daily_models(crypto, prices)

    except Exception as exc:
        raise self.retry(exc=exc)


@shared_task
def sync_all_cryptos_daily_prices():
    from ..models import Crypto

    job = group(
        sync_crypto_daily_prices.s(crypto.id) for crypto in Crypto.objects.all()
    )
    job.apply_async()
