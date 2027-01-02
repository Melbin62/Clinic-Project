from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoError
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from core.audit import log_action

from .views import set_auth_cookies

User = get_user_model()


def _set_password(user, password):
    try:
        validate_password(password, user)
    except DjangoError as e:
        raise ValidationError({"new_password": e.messages})
    user.set_password(password)
    user.save(update_fields=["password", "updated_at"])
    for token in OutstandingToken.objects.filter(user=user):  # log out other sessions
        BlacklistedToken.objects.get_or_create(token=token)


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not request.user.check_password(request.data.get("current_password", "")):
            raise ValidationError({"current_password": ["Wrong password."]})
        _set_password(request.user, request.data.get("new_password", ""))
        log_action(request, "update", "password", request.user.id)
        response = Response({"detail": "Password changed."})
        refresh = RefreshToken.for_user(request.user)
        set_auth_cookies(response, str(refresh.access_token), str(refresh))
        return response


class PasswordResetView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "reset"

    def post(self, request):
        email = str(request.data.get("email", "")).strip()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            send_mail("Reset your password", link, None, [user.email])
        # same answer either way, so nobody can check which emails exist
        return Response({"detail": "If the email exists, a reset link has been sent."})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "reset"

    def post(self, request):
        try:
            pk = urlsafe_base64_decode(request.data.get("uid", "")).decode()
            user = User.objects.get(pk=pk, is_active=True)
        except (ValueError, TypeError, User.DoesNotExist):
            user = None
        if not user or not default_token_generator.check_token(user, request.data.get("token", "")):
            raise ValidationError({"detail": "This link is invalid or has expired."})
        _set_password(user, request.data.get("new_password", ""))
        return Response({"detail": "Password reset. You can log in now."})