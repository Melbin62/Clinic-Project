from django.shortcuts import render

from django.conf import settings
from rest_framework_simplejwt.exceptions import InvalidToken

# Create your views here.
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import generics
from rest_framework.views import APIView

from core.audit import log_action
from core.permissions import DjangoPermissionRequired

from . import services
from .models import AuditLog, ClinicSetting
from .serializers import (AuditLogSerializer, ClinicSettingSerializer,
                          RoleSerializer, UserSerializer)

User = get_user_model()

def set_auth_cookies(response, access=None, refresh=None):
    common = {
        "httponly": True,
        "secure": settings.AUTH_COOKIE_SECURE,
        "samesite": settings.AUTH_COOKIE_SAMESITE,
    }
    if access:
        response.set_cookie(
            settings.AUTH_COOKIE_ACCESS, access, path="/",
            max_age=int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()), **common,
        )
    if refresh:
        response.set_cookie(
            settings.AUTH_COOKIE_REFRESH, refresh, path="/api/auth/",
            max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()), **common,
        )

class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"  # 5 attempts per minute

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            access = response.data.pop("access")
            refresh = response.data.pop("refresh")
            set_auth_cookies(response, access, refresh)
            response.data = {"detail": "Logged in."}
        return response


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        raw = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        if not raw:
            return Response({"detail": "No refresh token."}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = self.get_serializer(data={"refresh": raw})
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0])
        data = serializer.validated_data
        response = Response({"detail": "Refreshed."})
        set_auth_cookies(response, data["access"], data.get("refresh"))
        return response


class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        raw = request.COOKIES.get(settings.AUTH_COOKIE_REFRESH)
        if raw:
            try:
                RefreshToken(raw).blacklist()
            except TokenError:
                pass
        response = Response(status=status.HTTP_204_NO_CONTENT)
        samesite = settings.AUTH_COOKIE_SAMESITE
        response.delete_cookie(settings.AUTH_COOKIE_ACCESS, path="/", samesite=samesite)
        response.delete_cookie(settings.AUTH_COOKIE_REFRESH, path="/api/auth/", samesite=samesite)
        return response

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        group = user.groups.first()
        return Response({
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone,
            "role": group.name if group else None,
            "permissions": sorted(user.get_all_permissions()),
        })
        
class UserListCreateView(generics.ListCreateAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all().order_by("id")
    required_permission = {"GET": "accounts.view_user", "POST": "accounts.add_user"}

    def perform_create(self, serializer):
        data = serializer.validated_data
        user = services.create_staff(
            email=data["email"], phone=data["phone"], full_name=data["full_name"],
            password=data.get("password"), role=data["role"],
        )
        serializer.instance = user
        log_action(self.request, "create", "user", user.id, {"email": user.email, "role": data["role"]})


class UserDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all()
    http_method_names = ["get", "patch"]
    required_permission = {"GET": "accounts.view_user", "PATCH": "accounts.change_user"}

    def perform_update(self, serializer):
        old = {"full_name": serializer.instance.full_name, "phone": serializer.instance.phone}
        role = serializer.validated_data.pop("role", None)
        serializer.validated_data.pop("password", None)
        user = serializer.save()
        if role:
            services.assign_role(user, role)
        log_action(self.request, "update", "user", user.id, {"old": old})


class UserActiveView(APIView):
    required_permission = "accounts.change_user"
    activate = True

    def post(self, request, pk):
        user = generics.get_object_or_404(User, pk=pk)
        if not self.activate and user == request.user:
            return Response({"detail": "You cannot deactivate yourself."}, status=400)
        user.is_active = self.activate
        user.save(update_fields=["is_active", "updated_at"])
        log_action(request, "update", "user", user.id, {"is_active": self.activate})
        return Response({"id": user.id, "is_active": user.is_active})


class RoleListView(generics.ListAPIView):
    serializer_class = RoleSerializer
    queryset = Group.objects.all().order_by("id")
    required_permission = "auth.view_group"


class RoleDetailView(APIView):
    required_permission = "auth.change_group"

    def patch(self, request, pk):
        group = generics.get_object_or_404(Group, pk=pk)
        current = request.user.groups.first()
        if current and current.pk == group.pk:
            return Response({"detail": "You cannot edit your own role."}, status=403)
        old = RoleSerializer(group).data["permissions"]
        try:
            services.set_role_permissions(group, request.data.get("permissions", []))
        except ValueError as e:
            return Response({"detail": str(e)}, status=400)
        log_action(request, "update", "role", group.id, {"old": old, "new": request.data.get("permissions")})
        return Response(RoleSerializer(group).data)


class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    queryset = AuditLog.objects.all()
    required_permission = "accounts.view_auditlog"


class SettingsView(APIView):
    required_permission = {"GET": "accounts.manage_settings", "PATCH": "accounts.manage_settings"}

    def get(self, request):
        return Response(ClinicSettingSerializer(ClinicSetting.objects.all(), many=True).data)

    def patch(self, request):
        for key, value in request.data.items():
            ClinicSetting.objects.update_or_create(key=key, defaults={"value": value})
        log_action(request, "update", "settings", "", dict(request.data))
        return self.get(request)