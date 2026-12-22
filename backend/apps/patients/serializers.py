from django.utils import timezone
from rest_framework import serializers

from . import services
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()
    age_years = serializers.IntegerField(write_only=True, required=False, min_value=0, max_value=130)
    date_of_birth = serializers.DateField(required=False)
    national_id_number = serializers.CharField(write_only=True, required=False, allow_blank=True)
    consent = serializers.BooleanField(write_only=True, required=False)

    class Meta:
        model = Patient
        fields = [
            "id", "patient_code", "title", "first_name", "last_name", "gender",
            "date_of_birth", "dob_is_estimated", "age", "age_years", "marital_status",
            "phone", "email", "address", "pin_code", "state", "city", "locality",
            "national_id_type", "national_id_number", "national_id_last4",
            "blood_group", "allergies", "chronic_conditions",
            "emergency_contact_name", "emergency_contact_phone",
            "consent", "consent_accepted_at", "is_active", "created_at",
        ]
        read_only_fields = ["patient_code", "dob_is_estimated", "national_id_last4",
                            "consent_accepted_at", "is_active", "created_at"]

    def get_age(self, obj):
        today = timezone.localdate()
        dob = obj.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    def validate(self, attrs):
        if self.instance is None:
            if "date_of_birth" not in attrs and "age_years" not in attrs:
                raise serializers.ValidationError({"date_of_birth": ["Give date_of_birth or age_years."]})
            if not attrs.get("consent"):
                raise serializers.ValidationError({"consent": ["Patient consent is required."]})
        dob = attrs.get("date_of_birth")
        if dob and dob > timezone.localdate():
            raise serializers.ValidationError({"date_of_birth": ["Date of birth cannot be in the future."]})
        return attrs

    def create(self, validated_data):
        return services.create_patient(**validated_data)

    def update(self, instance, validated_data):
        return services.update_patient(instance, **validated_data)