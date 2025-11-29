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
