from django.contrib import admin

from ..models import Crypto, CryptoPrice5m, CryptoPriceDaily, UserCryptoSettings

admin.site.register([Crypto, CryptoPrice5m, CryptoPriceDaily, UserCryptoSettings])
