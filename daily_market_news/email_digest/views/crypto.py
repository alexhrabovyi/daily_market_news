from rest_framework import mixins, status, viewsets
from rest_framework.exceptions import NotFound
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Crypto, CryptoPrice5m, CryptoPriceDaily
from ..serializers import (
    CryptoPrice5mSerializer,
    CryptoPriceDailySerializer,
    CryptoSerializer,
)
from ..utils import get_current_ms_timestamp


class BaseRetrieveCryptoPrices(APIView):
    permission_classes = [IsAuthenticated]

    price_model = None
    serializer_class = None
    period_ms = None

    def get(self, request):
        coin_id = request.query_params.get("id")

        if not coin_id:
            raise NotFound("Coin id wasn't provided")

        try:
            crypto = Crypto.objects.get(id=coin_id)
        except Crypto.DoesNotExist:
            raise NotFound("This crypto currency doesn't exist")

        now_ms_timestamp = get_current_ms_timestamp()
        from_ms_timestamp = now_ms_timestamp - self.period_ms

        queryset = self.price_model.objects.order_by("timestamp").filter(
            crypto=crypto, timestamp__gte=from_ms_timestamp
        )

        serializer = self.serializer_class(queryset, many=True)

        return Response(
            data=serializer.data,
            status=status.HTTP_200_OK,
        )


class RetriveCrypto5mPrices(BaseRetrieveCryptoPrices):
    price_model = CryptoPrice5m
    serializer_class = CryptoPrice5mSerializer
    period_ms = 24 * 60 * 60 * 1000


class RetriveCryptoDailyPrices(BaseRetrieveCryptoPrices):
    price_model = CryptoPriceDaily
    serializer_class = CryptoPriceDailySerializer
    period_ms = 365 * 24 * 60 * 60 * 1000


class RetrieveAllCryptos(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CryptoSerializer
    queryset = Crypto.objects.all()


class CryptosInDashboard(viewsets.GenericViewSet, mixins.ListModelMixin):
    serializer_class = CryptoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.request.user.user_crypto_settings.cryptos_in_dashboard.all()

    def create(self, request, *args, **kwargs):
        crypto_id = request.data.get("id")
        if not crypto_id:
            return Response(
                {"error": "Crypto id is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            crypto = Crypto.objects.get(id=crypto_id)
        except Crypto.DoesNotExist:
            return Response(
                {"error": "Crypto not found"}, status=status.HTTP_404_NOT_FOUND
            )

        self.request.user.user_crypto_settings.cryptos_in_dashboard.add(crypto)

        serializer = self.serializer_class(crypto)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, pk=None, *args, **kwargs):
        try:
            crypto = Crypto.objects.get(id=pk)
        except Crypto.DoesNotExist:
            return Response(
                {"error": "Crypto not found"}, status=status.HTTP_404_NOT_FOUND
            )

        self.request.user.user_crypto_settings.cryptos_in_dashboard.remove(crypto)
        return Response({"status": "removed"}, status=status.HTTP_200_OK)
