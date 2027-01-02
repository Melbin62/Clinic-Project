from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers
from rest_framework.views import APIView

from apps.patients.permissions import IsPatient
from core.audit import log_action

from .models import Consultation, Document, Prescription
from .serializers import DocumentSerializer, PrescriptionSerializer


class VisitSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.user.full_name")

    class Meta:
        model = Consultation
        fields = ["id", "doctor_name", "diagnosis", "advice", "follow_up_date", "created_at"]


class MyDocumentSerializer(DocumentSerializer):
    class Meta(DocumentSerializer.Meta):
        fields = ["id", "file", "document_type", "created_at"]


class MyVisitsView(generics.ListAPIView):
    serializer_class = VisitSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return Consultation.objects.filter(
            appointment__patient=self.request.patient).select_related("doctor__user")


class MyPrescriptionsView(generics.ListAPIView):
    serializer_class = PrescriptionSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return Prescription.objects.filter(
            consultation__appointment__patient=self.request.patient).prefetch_related("items__medicine")


class MyDocumentsView(generics.ListCreateAPIView):
    serializer_class = MyDocumentSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return Document.objects.filter(patient=self.request.patient, is_active=True)

    def perform_create(self, serializer):
        document = serializer.save(patient=self.request.patient, uploaded_by=self.request.user)
        log_action(self.request, "create", "document", document.id)


class MyDocumentDownloadView(APIView):
    permission_classes = [IsPatient]

    def get(self, request, pk):
        document = get_object_or_404(Document, pk=pk, patient=request.patient, is_active=True)
        log_action(request, "view", "document", pk)
        return FileResponse(document.file.open("rb"), as_attachment=True)