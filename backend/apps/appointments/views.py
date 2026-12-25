from django.shortcuts import render

# Create your views here.
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.doctors import services as doctor_services
from core.audit import log_action
from core.permissions import ReadAuthenticatedWritePermission

from . import services
from .models import AppointmentSlot
from .serializers import GenerateSlotsSerializer, SlotSerializer

from django.utils import timezone

from .serializers import (AppointmentSerializer, BookSerializer, CancelSerializer,
                          RescheduleSerializer, WalkInSerializer)
from . import selectors


class SlotListView(generics.ListAPIView):
    serializer_class = SlotSerializer
    permission_classes = [ReadAuthenticatedWritePermission]

    def get_queryset(self):
        params = self.request.query_params
        qs = AppointmentSlot.objects.all()
        if params.get("doctor"):
            qs = qs.filter(doctor_id=params["doctor"])
        if params.get("date"):
            qs = qs.filter(slot_date=params["date"])
        if params.get("status"):
            qs = qs.filter(status=params["status"])
        return qs


class SlotGenerateView(APIView):
    required_permission = "appointments.add_appointmentslot"

    def post(self, request):
        serializer = GenerateSlotsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        created = doctor_services.generate_slots_for_doctor(
            request.user, data["doctor"], data["date_from"], data["date_to"])
        log_action(request, "create", "slots", data["doctor"],
                   {"from": str(data["date_from"]), "to": str(data["date_to"]), "created": created})
        return Response({"created": created}, status=201)


class SlotBlockView(APIView):
    required_permission = "appointments.change_appointmentslot"

    def patch(self, request, pk):
        slot = get_object_or_404(AppointmentSlot, pk=pk)
        doctor_services.assert_can_manage(request.user, slot.doctor_id)
        slot = services.block_slot(slot.pk)
        log_action(request, "update", "slot", slot.id, {"status": "blocked"})
        return Response(SlotSerializer(slot).data)
    
class AppointmentListCreateView(generics.ListCreateAPIView):
    serializer_class = AppointmentSerializer
    required_permission = {"GET": "appointments.view_appointment", "POST": "appointments.add_appointment"}

    def get_queryset(self):
        qs = selectors.visible_appointments(self.request.user)
        params = self.request.query_params
        for param, field in [("date", "appointment_date"), ("doctor", "doctor_id"),
                             ("status", "status"), ("patient", "patient_id")]:
            if params.get(param):
                qs = qs.filter(**{field: params[param]})
        return qs

    def create(self, request, *args, **kwargs):
        serializer = BookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        appointment = services.book_appointment(
            d["patient"], d["slot"], d["source"], d.get("reason", ""), request.user)
        log_action(request, "create", "appointment", appointment.id)
        fresh = selectors.visible_appointments(request.user).get(pk=appointment.pk)
        return Response(AppointmentSerializer(fresh).data, status=201)


class AppointmentDetailView(generics.RetrieveAPIView):
    serializer_class = AppointmentSerializer
    required_permission = "appointments.view_appointment"

    def get_queryset(self):
        return selectors.visible_appointments(self.request.user)


class QueueView(generics.ListAPIView):
    serializer_class = AppointmentSerializer
    required_permission = "appointments.view_appointment"

    def get_queryset(self):
        qs = selectors.visible_appointments(self.request.user).filter(
            appointment_date=timezone.localdate(), status__in=["checked_in", "in_consultation"]
        ).order_by("checked_in_at")
        doctor = self.request.query_params.get("doctor")
        return qs.filter(doctor_id=doctor) if doctor else qs


class WalkInView(APIView):
    required_permission = "appointments.add_appointment"

    def post(self, request):
        serializer = WalkInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        appointment = services.create_walk_in(d["patient"], d["doctor"], d.get("reason", ""), request.user)
        log_action(request, "create", "appointment", appointment.id, {"walk_in": True})
        fresh = selectors.visible_appointments(request.user).get(pk=appointment.pk)
        return Response(AppointmentSerializer(fresh).data, status=201)


class AppointmentActionView(APIView):
    """Base for confirm, check-in, start, complete, no-show, cancel and reschedule."""
    action_name = ""

    def run(self, request, appointment):
        raise NotImplementedError

    def post(self, request, pk):
        appointment = get_object_or_404(selectors.visible_appointments(request.user), pk=pk)
        self.run(request, appointment)
        log_action(request, "update", "appointment", pk, {"action": self.action_name})
        fresh = selectors.visible_appointments(request.user).get(pk=pk)
        return Response(AppointmentSerializer(fresh).data)


class ConfirmView(AppointmentActionView):
    action_name = "confirm"
    required_permission = "appointments.confirm_appointment"

    def run(self, request, appointment):
        services.confirm(appointment.pk)


class CheckInView(AppointmentActionView):
    action_name = "check_in"
    required_permission = "appointments.checkin_appointment"

    def run(self, request, appointment):
        services.check_in(appointment.pk)


class StartView(AppointmentActionView):
    action_name = "start"
    required_permission = "appointments.start_consultation"

    def run(self, request, appointment):
        services.start(appointment.pk)


class CompleteView(AppointmentActionView):
    action_name = "complete"
    required_permission = "appointments.complete_appointment"

    def run(self, request, appointment):
        services.complete(appointment.pk)


class NoShowView(AppointmentActionView):
    action_name = "no_show"
    required_permission = "appointments.mark_no_show"

    def run(self, request, appointment):
        services.mark_no_show(appointment.pk)


class CancelView(AppointmentActionView):
    action_name = "cancel"
    required_permission = "appointments.change_appointment"

    def run(self, request, appointment):
        serializer = CancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.cancel(appointment.pk, serializer.validated_data.get("reason", ""))


class RescheduleView(AppointmentActionView):
    action_name = "reschedule"
    required_permission = "appointments.change_appointment"
    http_method_names = ["patch", "options"]
    patch = AppointmentActionView.post

    def run(self, request, appointment):
        serializer = RescheduleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.reschedule(appointment.pk, serializer.validated_data["slot"])