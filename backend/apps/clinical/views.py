from django.shortcuts import render

# Create your views here.
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.appointments import services as appointments
from apps.patients import services as patients
from core.audit import log_action

from . import services
from .models import Consultation, Document, Prescription, Vitals
from .serializers import (ConsultationSerializer, DocumentSerializer,
                          PrescriptionSerializer, VitalsSerializer)


def validated(serializer_class, request, **kwargs):
    serializer = serializer_class(data=request.data, **kwargs)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


class VitalsView(APIView):
    required_permission = {"GET": "clinical.view_vitals", "POST": "clinical.add_vitals"}

    def get(self, request, pk):
        appointment = appointments.get_visible(request.user, pk)
        log_action(request, "view", "vitals", pk)
        return Response(VitalsSerializer(Vitals.objects.filter(appointment=appointment), many=True).data)

    def post(self, request, pk):
        vitals = services.record_vitals(request.user, pk, validated(VitalsSerializer, request))
        log_action(request, "create", "vitals", vitals.id)
        return Response(VitalsSerializer(vitals).data, status=201)


class VitalsDetailView(generics.UpdateAPIView):
    serializer_class = VitalsSerializer
    queryset = Vitals.objects.all()
    http_method_names = ["patch"]
    required_permission = "clinical.change_vitals"

    def perform_update(self, serializer):
        serializer.save()
        log_action(self.request, "update", "vitals", serializer.instance.id)


class ConsultationView(APIView):
    required_permission = {"GET": "clinical.view_consultation", "POST": "clinical.write_consultation"}

    def get(self, request, pk):
        appointment = appointments.get_visible(request.user, pk)
        note = get_object_or_404(Consultation, appointment=appointment)
        log_action(request, "view", "consultation", note.id)
        return Response(ConsultationSerializer(note).data)

    def post(self, request, pk):
        note = services.create_consultation(request.user, pk, validated(ConsultationSerializer, request))
        log_action(request, "create", "consultation", note.id)
        return Response(ConsultationSerializer(note).data, status=201)


class ConsultationDetailView(generics.UpdateAPIView):
    serializer_class = ConsultationSerializer
    queryset = Consultation.objects.all()
    http_method_names = ["patch"]
    required_permission = "clinical.write_consultation"

    def perform_update(self, serializer):
        services.assert_author(self.request.user, serializer.instance.doctor_id)
        serializer.save()
        log_action(self.request, "update", "consultation", serializer.instance.id)


class PatientConsultationsView(generics.ListAPIView):
    serializer_class = ConsultationSerializer
    required_permission = "clinical.view_consultation"

    def get_queryset(self):
        log_action(self.request, "view", "patient_consultations", self.kwargs["patient_id"])
        return Consultation.objects.filter(appointment__patient_id=self.kwargs["patient_id"])


class PrescriptionCreateView(APIView):
    required_permission = "clinical.write_prescription"

    def post(self, request, pk):
        note = get_object_or_404(Consultation, pk=pk)
        data = validated(PrescriptionSerializer, request)
        prescription = services.create_prescription(
            request.user, note, data["items"], data.get("notes", ""))
        log_action(request, "create", "prescription", prescription.id)
        return Response(PrescriptionSerializer(prescription).data, status=201)


class PrescriptionDetailView(APIView):
    required_permission = {"GET": "clinical.view_prescription", "PATCH": "clinical.write_prescription"}

    def get(self, request, pk):
        prescription = get_object_or_404(Prescription, pk=pk)
        log_action(request, "view", "prescription", pk)
        return Response(PrescriptionSerializer(prescription).data)

    def patch(self, request, pk):
        get_object_or_404(Prescription, pk=pk)
        data = validated(PrescriptionSerializer, request, partial=True)
        prescription = services.update_prescription(
            request.user, pk, data.get("items"), data.get("notes"))
        log_action(request, "update", "prescription", pk)
        return Response(PrescriptionSerializer(prescription).data)


class PatientPrescriptionsView(generics.ListAPIView):
    serializer_class = PrescriptionSerializer
    required_permission = "clinical.view_prescription"

    def get_queryset(self):
        log_action(self.request, "view", "patient_prescriptions", self.kwargs["patient_id"])
        return Prescription.objects.filter(consultation__appointment__patient_id=self.kwargs["patient_id"])


class DocumentListCreateView(generics.ListCreateAPIView):
    serializer_class = DocumentSerializer
    required_permission = {"GET": "clinical.view_document", "POST": "clinical.add_document"}

    def get_queryset(self):
        return Document.objects.filter(patient_id=self.kwargs["patient_id"], is_active=True)

    def perform_create(self, serializer):
        patient_id = self.kwargs["patient_id"]
        if not patients.patient_is_active(patient_id):
            raise ValidationError({"patient": ["Patient not found."]})
        note = serializer.validated_data.get("consultation")
        if note and note.appointment.patient_id != patient_id:
            raise ValidationError({"consultation": ["This belongs to another patient."]})
        document = serializer.save(patient_id=patient_id, uploaded_by=self.request.user)
        log_action(self.request, "create", "document", document.id)


class DocumentDetailView(APIView):
    required_permission = {"GET": "clinical.view_document", "DELETE": "clinical.delete_document"}

    def get(self, request, pk):
        document = get_object_or_404(Document, pk=pk, is_active=True)
        log_action(request, "view", "document", pk)
        return FileResponse(document.file.open("rb"), as_attachment=True)

    def delete(self, request, pk):
        document = get_object_or_404(Document, pk=pk, is_active=True)
        document.is_active = False  # soft delete
        document.save(update_fields=["is_active", "updated_at"])
        log_action(request, "delete", "document", pk)
        return Response(status=204)