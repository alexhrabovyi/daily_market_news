import requests
from decouple import config

from ..models import Crypto, CryptoPrice5m, CryptoPriceDaily
from ..utils import get_current_ms_timestamp

BASE_URL = "https://api.coingecko.com/api/v3"

api_key = config("COINGECKO_API_KEY")


def fetch_cryptocurrencies_list():
    print(api_key)

    url = f"{BASE_URL}/coins/list"
    headers = {"x-cg-demo-api-key": api_key}

    resp = requests.get(url, headers=headers)
    resp.raise_for_status()

    return resp.json()


def create_crypto_models(all_coins):
    groups = {}

    # pick first 5 coins for every letter, because api returns more than 19k coins
    # which would require paid plans to fetch daily and yearly historic charts
    for coin in all_coins:
        first = coin["name"][0].lower()
        if first.isalpha():
            if first not in groups:
                groups[first] = []
            if len(groups[first]) < 3:
                groups[first].append(coin)

    coins = [item for sub in groups.values() for item in sub]

    existing_symbols = set(
        Crypto.objects.filter(name__in=[c["name"] for c in coins]).values_list(
            "name", flat=True
        )
    )

    to_create = [
        Crypto(
            external_id=obj["id"],
            symbol=obj["symbol"],
            name=obj["name"],
        )
        for obj in coins
        if obj["name"] not in existing_symbols
    ]

    Crypto.objects.bulk_create(to_create, ignore_conflicts=True)


def fetch_and_create_crypto_models():
    unparsed_json = fetch_cryptocurrencies_list()
    create_crypto_models(unparsed_json)


def fetch_prices(coin_id, from_timestamp, to_timestamp):
    url = f"{BASE_URL}/coins/{coin_id}/market_chart/range"
    headers = {"x-cg-demo-api-key": api_key}
    params = {
        "vs_currency": "usd",
        "precision": "2",
        "from": from_timestamp,
        "to": to_timestamp,
    }

    resp = requests.get(url, headers=headers, params=params)
    resp.raise_for_status()

    return resp.json()["prices"]


def fetch_5m_prices(coin_id):
    last_price = (
        CryptoPrice5m.objects.filter(crypto__external_id=coin_id)
        .order_by("-timestamp")
        .first()
    )

    now_ms_timestamp = get_current_ms_timestamp()
    yesterday_ms_timestamp = now_ms_timestamp - 24 * 60 * 60 * 1000

    if not last_price:
        from_ms_timestamp = yesterday_ms_timestamp
    else:
        last_price_timestamp = last_price.timestamp

        if last_price_timestamp < yesterday_ms_timestamp:
            from_ms_timestamp = yesterday_ms_timestamp
        else:
            from_ms_timestamp = last_price_timestamp + 1

    return fetch_prices(coin_id, from_ms_timestamp, now_ms_timestamp)


def create_crypto_price_5m_models(crypto, prices):
    to_create = [
        CryptoPrice5m(crypto=crypto, price=price, timestamp=timestamp)
        for timestamp, price in prices
    ]

    CryptoPrice5m.objects.bulk_create(to_create, ignore_conflicts=True)


def delete_old_crypto_price_5m_models():
    yesterday_timestamp = get_current_ms_timestamp() - 24 * 60 * 60 * 1000
    deleted_count, _ = CryptoPrice5m.objects.filter(
        timestamp__lt=yesterday_timestamp
    ).delete()

    print(f"Deleted {deleted_count} 5m prices fetched more than 24 hours ago")


def fetch_daily_prices(coin_id):
    now_ms_timestamp = get_current_ms_timestamp()
    year_ago_ms_timestamp = now_ms_timestamp - 365 * 24 * 60 * 60 * 1000

    return fetch_prices(coin_id, year_ago_ms_timestamp, now_ms_timestamp)


def create_crypto_price_daily_models(crypto, prices):
    to_create = [
        CryptoPriceDaily(crypto=crypto, price=price, timestamp=timestamp)
        for timestamp, price in prices
    ]

    CryptoPriceDaily.objects.bulk_create(to_create, ignore_conflicts=True)
