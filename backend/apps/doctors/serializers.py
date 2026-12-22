from rest_framework import serializers

from apps.accounts import services as accounts

from . import services
from .models import Department, Doctor


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "name", "description", "is_active"]


class DoctorSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name")
    email = serializers.EmailField(source="user.email")
    phone = serializers.CharField(source="user.phone", max_length=15)
    password = serializers.CharField(write_only=True, min_length=8, required=False)
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Doctor
        fields = ["id", "full_name", "email", "phone", "password", "department", "department_name",
                  "qualification", "registration_number", "consultation_fee",
                  "slot_minutes", "is_available"]

    def validate(self, attrs):
        user = attrs.get("user", {})
        exclude = self.instance.user_id if self.instance else None
        errors = accounts.find_conflicts(user.get("email"), user.get("phone"), exclude)
        if self.instance is None and "password" not in attrs:
            errors["password"] = ["This field is required."]
        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def create(self, validated_data):
        user_data = validated_data.pop("user")
        password = validated_data.pop("password")
        return services.create_doctor(user_data, password, **validated_data)

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", None)
        validated_data.pop("password", None)
        return services.update_doctor(instance, user_data, **validated_data)