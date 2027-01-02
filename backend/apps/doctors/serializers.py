from rest_framework import serializers

from apps.accounts import services as accounts

from . import services
from .models import Department, Doctor, DoctorSchedule, DoctorLeave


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
    def to_representation(self, obj):
        data = super().to_representation(obj)
        request = self.context.get("request")
        if request and request.user.groups.filter(name="patient").exists():
            data.pop("email")
            data.pop("phone")
        return data
    
class ScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorSchedule
        fields = ["id", "weekday", "start_time", "end_time", "break_start", "break_end"]

    def validate_weekday(self, value):
        if not 0 <= value <= 6:
            raise serializers.ValidationError("Weekday must be 0 (Monday) to 6 (Sunday).")
        return value

    def validate(self, attrs):
        def get(key):
            return attrs.get(key, getattr(self.instance, key, None))

        start, end = get("start_time"), get("end_time")
        b_start, b_end = get("break_start"), get("break_end")
        errors = {}
        if start and end and end <= start:
            errors["end_time"] = ["End time must be after start time."]
        if (b_start is None) != (b_end is None):
            errors["break_start"] = ["Give both break_start and break_end, or neither."]
        elif b_start and not (start <= b_start < b_end <= end):
            errors["break_start"] = ["The break must be inside working hours."]

        doctor = self.context.get("doctor") or self.instance.doctor
        clash = DoctorSchedule.objects.filter(doctor=doctor, weekday=get("weekday"))
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            errors["weekday"] = ["This doctor already has a schedule for that weekday."]
        if errors:
            raise serializers.ValidationError(errors)
        return attrs


class LeaveSerializer(serializers.ModelSerializer):
    class Meta:
        model = DoctorLeave
        fields = ["id", "start_date", "end_date", "reason"]

    def validate(self, attrs):
        if attrs["end_date"] < attrs["start_date"]:
            raise serializers.ValidationError({"end_date": ["End date cannot be before start date."]})
        return attrs
    
