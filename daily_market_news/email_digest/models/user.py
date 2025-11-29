from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, first_name, last_name, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email must be set")
        elif not (first_name or last_name):
            raise ValueError("First name and last name must be set")

        email = self.normalize_email(email)

        user = self.model(
            email=email, first_name=first_name, last_name=last_name, **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(
        self, first_name, last_name, email, password=None, **extra_fields
    ):
        is_active = extra_fields.setdefault("is_active", True)
        is_superuser = extra_fields.setdefault("is_superuser", True)

        if is_active is not True:
            raise ValueError("Superuser must have is_active=True.")
        if is_superuser is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(first_name, last_name, email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(max_length=100, blank=False)
    last_name = models.CharField(max_length=100, blank=False)
    email = models.EmailField(max_length=255, blank=False, unique=True)

    is_email_confirmed = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        indexes = [
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return self.email

    @property
    def is_staff(self):
        return self.is_superuser
