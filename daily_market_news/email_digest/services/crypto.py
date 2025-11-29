import json

import requests
from decouple import config

from ..models import Crypto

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
