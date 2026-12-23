from django.utils import timezone
from rest_framework import serializers

from .models import AppointmentSlot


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