from django.contrib.auth import get_user_model
from rest_framework import serializers

from .. import validators

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(
        min_length=2,
        max_length=100,
        validators=[validators.NameValidator("First name")],
        required=False,
    )
    last_name = serializers.CharField(
        min_length=2,
        max_length=100,
        validators=[validators.NameValidator("Last name")],
        required=False,
    )

    email = serializers.EmailField(required=False, allow_blank=False)

    def validate_email(self, value):
        exists = User.objects.filter(email=value).exists()

        if exists:
            raise serializers.ValidationError("User with this email already exists")

        return value

    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "email", "is_email_confirmed"]
        read_only_fields = ["id", "is_email_confirmed"]
