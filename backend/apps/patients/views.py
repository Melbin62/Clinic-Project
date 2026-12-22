from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from core.audit import log_action

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateView(generics.ListCreateAPIView):
    serializer_class = PatientSerializer
    queryset = Patient.objects.filter(is_active=True)
    filter_backends = [SearchFilter]
    search_fields = ["first_name", "last_name", "phone", "patient_code"]
    required_permission = {"GET": "patients.view_patient", "POST": "patients.add_patient"}

    def perform_create(self, serializer):
        patient = serializer.save()
        log_action(self.request, "create", "patient", patient.id)


class PatientDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = PatientSerializer
    queryset = Patient.objects.filter(is_active=True)
    http_method_names = ["get", "patch"]
    required_permission = {"GET": "patients.view_patient", "PATCH": "patients.change_patient"}

    def retrieve(self, request, *args, **kwargs):
        patient = self.get_object()
        log_action(request, "view", "patient", patient.id)
        return Response(self.get_serializer(patient).data)

    def perform_update(self, serializer):
        patient = serializer.save()
        log_action(self.request, "update", "patient", patient.id)