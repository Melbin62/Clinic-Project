from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import serializers

from .models import AuditLog, ClinicSetting
from .roles import ROLES

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=ROLES, write_only=True)
    role_name = serializers.SerializerMethodField()
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "phone", "full_name", "is_active",
                  "role", "role_name", "password", "created_at"]
        read_only_fields = ["is_active", "created_at"]

    def get_role_name(self, obj):
        group = obj.groups.first()
        return group.name if group else None


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ["id", "name", "permissions"]

    def get_permissions(self, obj):
        return sorted(
            f"{p.content_type.app_label}.{p.codename}" for p in obj.permissions.select_related("content_type")
        )


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ["id", "user", "action", "entity", "entity_id", "details", "ip_address", "created_at"]


class ClinicSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClinicSetting
        fields = ["key", "value"]