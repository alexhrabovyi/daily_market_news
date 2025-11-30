from django.conf import settings
from django.db import models


class Crypto(models.Model):
    external_id = models.CharField(max_length=100, unique=True)
    symbol = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["symbol", "name"], name="unique_name_by_symbol"
            )
        ]

    def __str__(self):
        return self.name


class BaseCryptoPrice(models.Model):
    crypto = models.ForeignKey(Crypto, on_delete=models.CASCADE)
    timestamp = models.PositiveBigIntegerField(db_index=True)
    price = models.DecimalField(max_digits=20, decimal_places=2)

    class Meta:
        abstract = True

    def __str__(self):
        return str(self.price)


class CryptoPrice5m(BaseCryptoPrice):
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["crypto", "timestamp"], name="unique_timestamp_for_5m_price"
            )
        ]


class CryptoPriceDaily(BaseCryptoPrice):
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["crypto", "timestamp"], name="unique_timestamp_for_daily_price"
            )
        ]


class UserCryptoSettings(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_crypto_settings",
    )
    cryptos_in_dashboard = models.ManyToManyField(
        Crypto, related_name="user_crypto_settings", blank=True
    )

    def __str__(self):
        return f"{self.user.email}'s crypto settings"
