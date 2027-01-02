from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.accounts import services as accounts
from core.audit import log_action

from . import services
from .models import Patient
from .permissions import IsPatient


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    phone = serializers.CharField(validators=[RegexValidator(r"^\d{10,15}$", "Enter 10 to 15 digits.")])
    password = serializers.CharField(write_only=True)
    title = serializers.ChoiceField(choices=Patient.TITLES)
    first_name = serializers.CharField(max_length=80)
    last_name = serializers.CharField(max_length=69)
    gender = serializers.ChoiceField(choices=Patient.GENDERS)
    marital_status = serializers.ChoiceField(choices=Patient.MARITAL)
    date_of_birth = serializers.DateField()
    address = serializers.CharField()
    pin_code = serializers.CharField(max_length=10)
    state = serializers.CharField(max_length=60)
    city = serializers.CharField(max_length=60)
    locality = serializers.CharField(max_length=80)
    consent = serializers.BooleanField()

    def validate(self, attrs):
        errors = accounts.find_conflicts(attrs["email"], attrs["phone"])
        if not attrs["consent"]:
            errors["consent"] = ["Consent is required."]
        if attrs["date_of_birth"] > timezone.localdate():
            errors["date_of_birth"] = ["Cannot be in the future."]
        if errors:
            raise serializers.ValidationError(errors)
        validate_password(attrs["password"])
        return attrs


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.register_patient(**serializer.validated_data)
        return Response({"detail": "Account created. You can log in now."}, status=201)


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ["patient_code", "title", "first_name", "last_name", "gender", "date_of_birth",
                  "phone", "email", "address", "pin_code", "state", "city", "locality",
                  "blood_group", "allergies", "chronic_conditions",
                  "emergency_contact_name", "emergency_contact_phone"]
        read_only_fields = ["patient_code", "title", "first_name", "last_name", "gender",
                            "date_of_birth", "phone", "blood_group", "allergies", "chronic_conditions"]


class MyProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsPatient]
    http_method_names = ["get", "patch"]

    def get_object(self):
        return self.request.patient

    def perform_update(self, serializer):
        serializer.save()
        log_action(self.request, "update", "patient", self.request.patient.id)


class LinkAccountView(APIView):
    required_permission = "patients.change_patient"

    def post(self, request, pk):
        get_object_or_404(Patient, pk=pk, is_active=True)
        services.link_account(pk, request.data.get("email", ""))
        log_action(request, "update", "patient", pk, {"linked_account": True})
        return Response({"detail": "Account linked."})