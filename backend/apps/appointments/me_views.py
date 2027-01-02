from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.patients.permissions import IsPatient
from core.audit import log_action

from . import services
from .models import Appointment
from .serializers import AppointmentSerializer, CancelSerializer, RescheduleSerializer


def mine(request):
    return Appointment.objects.filter(patient=request.patient).select_related(
        "patient", "doctor__user", "slot")


class MyBookSerializer(serializers.Serializer):
    slot = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_blank=True, max_length=255)


class MyAppointmentsView(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return mine(self.request).order_by("-appointment_date", "-id")

    def post(self, request):
        s = MyBookSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        appointment = services.book_online(
            request.patient.id, s.validated_data["slot"],
            s.validated_data.get("reason", ""), request.user)
        log_action(request, "create", "appointment", appointment.id)
        return Response(AppointmentSerializer(mine(request).get(pk=appointment.pk)).data, status=201)


class MyCancelView(APIView):
    permission_classes = [IsPatient]

    def post(self, request, pk):
        get_object_or_404(mine(request), pk=pk, appointment_date__gte=timezone.localdate())
        s = CancelSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.cancel(pk, s.validated_data.get("reason", ""))
        log_action(request, "update", "appointment", pk, {"action": "cancel"})
        return Response(AppointmentSerializer(mine(request).get(pk=pk)).data)


class MyRescheduleView(APIView):
    permission_classes = [IsPatient]

    def patch(self, request, pk):
        get_object_or_404(mine(request), pk=pk, appointment_date__gte=timezone.localdate())
        s = RescheduleSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        services.reschedule(pk, s.validated_data["slot"])
        log_action(request, "update", "appointment", pk, {"action": "reschedule"})
        return Response(AppointmentSerializer(mine(request).get(pk=pk)).data)