from django.utils import timezone
from rest_framework import serializers

from apps.patients import services as patient_services
from .models import Appointment, AppointmentSlot

class SlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentSlot
        fields = ["id", "doctor", "slot_date", "start_time", "end_time", "status"]


class GenerateSlotsSerializer(serializers.Serializer):
    doctor = serializers.IntegerField()
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_from"] < timezone.localdate():
            raise serializers.ValidationError({"date_from": ["Cannot generate slots in the past."]})
        if attrs["date_to"] < attrs["date_from"]:
            raise serializers.ValidationError({"date_to": ["date_to cannot be before date_from."]})
        if (attrs["date_to"] - attrs["date_from"]).days > 62:
            raise serializers.ValidationError({"date_to": ["Generate at most 62 days at a time."]})
        return attrs
class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    patient_code = serializers.CharField(source="patient.patient_code", read_only=True)
    doctor_name = serializers.CharField(source="doctor.user.full_name", read_only=True)
    start_time = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = ["id", "patient", "patient_name", "patient_code", "doctor", "doctor_name", "slot",
                  "appointment_date", "start_time", "source", "token_number", "reason", "status",
                  "checked_in_at", "cancelled_reason", "created_at"]

    def get_patient_name(self, obj):
        p = obj.patient
        return f"{p.title} {p.first_name} {p.last_name}"

    def get_start_time(self, obj):
        return obj.slot.start_time if obj.slot else None


class _PatientField(serializers.IntegerField):
    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        if not patient_services.patient_is_active(value):
            raise serializers.ValidationError("Patient not found.")
        return value


class BookSerializer(serializers.Serializer):
    patient = _PatientField()
    slot = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True, max_length=255)
    source = serializers.ChoiceField(choices=["phone", "online"], default="phone")


class WalkInSerializer(serializers.Serializer):
    patient = _PatientField()
    doctor = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True, max_length=255)


class RescheduleSerializer(serializers.Serializer):
    slot = serializers.IntegerField()


class CancelSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, max_length=255)