from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

from .. import validators
from ..models import UserCryptoSettings

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField(
        write_only=True,
        required=True,
        min_length=5,
        max_length=100,
        validators=[validators.NameValidator("First name")],
    )
    last_name = serializers.CharField(
        write_only=True,
        required=True,
        min_length=5,
        max_length=100,
        validators=[validators.NameValidator("Last name")],
    )
    email = serializers.EmailField(
        write_only=True,
        required=True,
    )
    password = serializers.CharField(
        write_only=True,
        required=True,
        max_length=32,
    )

    def validate_email(self, value):
        exists = User.objects.filter(email=value).exists()

        if exists:
            raise serializers.ValidationError("User with this email already exists")

        return value

    def validate_password(self, value):
        try:
            validate_password(value, self.instance)
        except ValidationError as e:
            raise serializers.ValidationError([msg for msg in e.messages])

        return value

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserCryptoSettings.objects.create(user=user)

        return user


class ConfirmEmailSerializer(serializers.Serializer):
    token = serializers.CharField(required=True, write_only=True, max_length=255)


class RequestPasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True, write_only=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(
        required=True,
        write_only=True,
        max_length=255,
    )
    new_password = serializers.CharField(
        write_only=True,
        max_length=32,
    )

    def validate_password(self, value):
        try:
            validate_password(value, self.instance)
        except ValidationError as e:
            raise serializers.ValidationError([msg for msg in e.messages])

        return value
