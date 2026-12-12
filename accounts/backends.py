from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.db.models import Q

User = get_user_model()


class EmailOrRegNoBackend(ModelBackend):
    """Authenticate using email, registration number (DTH-YYYY-NNNN), or username."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        identifier = (username or kwargs.get('email') or '').strip()
        if not identifier or not password:
            return None
        user = User.objects.filter(
            Q(email__iexact=identifier)
            | Q(reg_no__iexact=identifier)
            | Q(username__iexact=identifier)
        ).first()
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
