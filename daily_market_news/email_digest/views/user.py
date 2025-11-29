from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated

from ..serializers import UserSerializer


class RetrieveUpdateUserProfile(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def update(self, request, *args, **kwargs):
        user = request.user
        new_email = request.data.get("email")

        if new_email and new_email != user.email:
            user.is_email_confirmed = False
            user.save(update_fields=["is_email_confirmed"])

        return super().update(request, *args, **kwargs)

    def get_object(self):
        return self.request.user
