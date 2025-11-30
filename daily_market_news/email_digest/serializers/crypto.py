from rest_framework import serializers

from ..models import Crypto, CryptoPrice5m, CryptoPriceDaily


class BaseCryptoPriceSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ["price", "timestamp"]
        read_only_fields = fields


class CryptoPrice5mSerializer(BaseCryptoPriceSerializer):
    class Meta(BaseCryptoPriceSerializer.Meta):
        model = CryptoPrice5m


class CryptoPriceDailySerializer(BaseCryptoPriceSerializer):
    class Meta(BaseCryptoPriceSerializer.Meta):
        model = CryptoPriceDaily


class CryptoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crypto
        fields = ["id", "symbol", "name"]
        read_only_fields = fields
