import re

from rest_framework import serializers

NAME_REGEX = re.compile(r"^[A-Za-zА-Яа-яЁёІіЇїЄєҐґ'\-\s]+$", re.UNICODE)


class NameValidator:
    def __init__(self, name):
        self.name = name

    def __call__(self, value):
        if not NAME_REGEX.match(value):
            raise serializers.ValidationError(
                [
                    f"{self.name} can only contain Cyrillic/Latin letters, spaces, apostrophe, and hyphen."
                ]
            )
