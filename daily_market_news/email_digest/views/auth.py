from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from ..models import EmailConfirmationToken, PasswordResetToken
from ..serializers import (
    ConfirmEmailSerializer,
    PasswordResetConfirmSerializer,
    RegisterSerializer,
    RequestPasswordResetSerializer,
)
from ..tasks import send_confirmation_email_task, send_password_reset_email_task
from ..utils import set_jwt_cookies

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        send_confirmation_email_task.delay(user.pk)

        return Response(
            data={"message": "User created", "user_id": user.pk},
            status=status.HTTP_201_CREATED,
        )


class ConfirmEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ConfirmEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data["token"]

        try:
            token_obj = EmailConfirmationToken.objects.select_related("user").get(
                token=token
            )
        except EmailConfirmationToken.DoesNotExist:
            raise NotFound("Invalid token")

        if token_obj.is_used:
            raise ValidationError("Token already used")

        if token_obj.expires_at < timezone.now():
            raise ValidationError("Token expired")

        user = token_obj.user

        if user.is_email_confirmed:
            raise ValidationError("Email already confirmed")

        token_obj.is_used = True
        token_obj.save()

        user.is_email_confirmed = True
        user.save()

        return Response({"status": "confirmed"})


class ResendEmailConfirmationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            user_id = request.data.get("user_id")
        except KeyError:
            raise NotFound("User id wasn't provided")

        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            raise NotFound("Invalid user id")

        last = (
            EmailConfirmationToken.objects.filter(user=user)
            .order_by("-created_at")
            .first()
        )

        if last:
            delta = timezone.now() - last.created_at
            seconds_passed = delta.total_seconds()

            if seconds_passed < 60:
                return Response(
                    {"status": "wait", "retry_after": int(60 - seconds_passed)},
                    status=429,
                )

        send_confirmation_email_task.delay(user.pk)

        return Response({"status": "sent", "retry_after": 60})


class CookieTokenObtainPairView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = TokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        access_token = data.get("access")
        refresh_token = data.get("refresh")

        response = Response({"access": access_token})

        if refresh_token:
            response = set_jwt_cookies(response, refresh_token)

        return response


class CookieTokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        print(request.COOKIES)

        try:
            raw_refresh_token = request.COOKIES[settings.SIMPLE_JWT["REFRESH_COOKIE"]]
        except KeyError:
            raise NotFound("Refresh cookie wasn't provided")

        data = {"refresh": raw_refresh_token}

        serializer = self.get_serializer(data=data)

        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])

        response = Response(serializer.validated_data, status=status.HTTP_200_OK)

        refresh_token = serializer.validated_data.get("refresh")

        if refresh_token:
            response = set_jwt_cookies(response, refresh_token)

            del response.data["refresh"]

        return response


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            refresh_cookie_name = settings.SIMPLE_JWT["REFRESH_COOKIE"]
            raw_refresh_token = request.COOKIES[refresh_cookie_name]
        except KeyError:
            raise NotFound("Refresh cookie wasn't provided")

        try:
            token = RefreshToken(raw_refresh_token)
            token.blacklist()
        except TokenError:
            return Response({"detail": "Token is invalid or expired"}, status=400)

        response = Response(
            {"detail": "Logged out"}, status=status.HTTP_205_RESET_CONTENT
        )

        response.delete_cookie(
            refresh_cookie_name,
        )

        return response


class RequestPasswordResetView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RequestPasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {
                    "detail": "If this email exists, a reset link has been sent.",
                    "retry_after": 60,
                }
            )

        last = (
            PasswordResetToken.objects.filter(user=user).order_by("-created_at").first()
        )

        if last:
            delta = timezone.now() - last.created_at
            seconds_passed = delta.total_seconds()

            if seconds_passed < 60:
                return Response(
                    {"detail": "Wait", "retry_after": int(60 - seconds_passed)},
                    status=429,
                )

        send_password_reset_email_task.delay(user.pk)

        return Response(
            {
                "detail": "If this email exists, a reset link has been sent.",
                "retry_after": 60,
            }
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data["token"]
        new_password = serializer.validated_data["new_password"]

        try:
            token_obj = PasswordResetToken.objects.select_related("user").get(
                token=token
            )
        except PasswordResetToken.DoesNotExist:
            return Response(
                {"detail": "Invalid or expired token"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = token_obj.user

        if not PasswordResetTokenGenerator().check_token(user, token):
            return Response(
                {"detail": "Invalid or expired token"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save()

        token_obj.delete()

        return Response(
            {"detail": "Password has been reset successfully"},
            status=status.HTTP_200_OK,
        )
