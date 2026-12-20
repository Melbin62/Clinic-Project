from django.conf import settings
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.authentication import JWTAuthentication

SAFE_METHODS = ("GET", "HEAD", "OPTIONS")


class CookieJWTAuthentication(JWTAuthentication):
    """Read the access token from the httpOnly cookie.
    Falls back to the Authorization header (useful for curl and tests)."""

    def authenticate(self, request):
        raw = request.COOKIES.get(settings.AUTH_COOKIE_ACCESS)
        if not raw:
            return super().authenticate(request)

        validated = self.get_validated_token(raw)
        user = self.get_user(validated)

        # CSRF defense: other websites cannot add this header
        if request.method not in SAFE_METHODS and request.headers.get("X-Requested-With") != "XMLHttpRequest":
            raise PermissionDenied("Missing X-Requested-With header.")
        return user, validated