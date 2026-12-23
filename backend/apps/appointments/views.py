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