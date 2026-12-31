from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.appointments import services as appointments
from core.audit import log_action

from . import selectors, services
from .models import Bill, Payment
from .receipt import build_receipt
from .serializers import (BillSerializer, CreateBillSerializer, PaymentSerializer,
                          PaySerializer, RefundSerializer, UpdateBillSerializer)


def bills():
    return Bill.objects.select_related("patient").prefetch_related("items", "payments__refunds")


def validated(serializer_class, request):
    serializer = serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def parse_day(value):
    try:
        day = parse_date(value)
    except ValueError:
        day = None
    if day is None:
        raise ValidationError({"date": ["Use YYYY-MM-DD."]})
    return day


def bill_response(bill_id, status=200):
    return Response(BillSerializer(bills().get(pk=bill_id)).data, status=status)


class BillListCreateView(generics.ListCreateAPIView):
    serializer_class = BillSerializer
    required_permission = {"GET": "billing.view_bill", "POST": "billing.add_bill"}

    def get_queryset(self):
        qs = bills()
        params = self.request.query_params
        if params.get("status"):
            qs = qs.filter(status=params["status"])
        if params.get("type"):
            qs = qs.filter(bill_type=params["type"])
        if params.get("date"):
            qs = qs.filter(created_at__date=parse_day(params["date"]))
        return qs

    def create(self, request, *args, **kwargs):
        d = validated(CreateBillSerializer, request)
        appointment = appointments.get_visible(request.user, d["appointment"])
        bill = services.create_clinic_bill(
            appointment, d.get("items", []), d["include_consultation"], d["discount"], request.user)
        log_action(request, "create", "bill", bill.id)
        return bill_response(bill.id, 201)


class BillDetailView(APIView):
    required_permission = {"GET": "billing.view_bill", "PATCH": "billing.change_bill"}

    def get(self, request, pk):
        get_object_or_404(Bill, pk=pk)
        log_action(request, "view", "bill", pk)
        return bill_response(pk)

    def patch(self, request, pk):
        get_object_or_404(Bill, pk=pk)
        d = validated(UpdateBillSerializer, request)
        # multipart or partial JSON: only change what was sent
        items = d.get("items") if "items" in request.data else None
        services.update_bill(pk, d.get("discount"), items)
        log_action(request, "update", "bill", pk)
        return bill_response(pk)


class CancelBillView(APIView):
    required_permission = "billing.cancel_bill"

    def post(self, request, pk):
        get_object_or_404(Bill, pk=pk)
        services.cancel_bill(pk)
        log_action(request, "update", "bill", pk, {"status": "cancelled"})
        return bill_response(pk)


class PayView(APIView):
    required_permission = "billing.record_payment"

    def post(self, request, pk):
        get_object_or_404(Bill, pk=pk)
        d = validated(PaySerializer, request)
        payment = services.record_payment(pk, request.user, **d)
        log_action(request, "create", "payment", payment.id)
        return bill_response(pk, 201)


class ReceiptView(APIView):
    required_permission = "billing.view_bill"

    def get(self, request, pk):
        bill = get_object_or_404(bills(), pk=pk)
        if not bill.payments.all():
            raise ValidationError({"detail": ["No payment recorded yet."]})
        log_action(request, "view", "receipt", pk)
        response = HttpResponse(build_receipt(bill), content_type="application/pdf")
        response["Content-Disposition"] = f'inline; filename="{bill.bill_number}.pdf"'
        return response


class PaymentListView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    queryset = Payment.objects.select_related("bill").prefetch_related("refunds")
    required_permission = "billing.view_payment"


class RefundView(APIView):
    required_permission = "billing.approve_refund"

    def post(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk)
        d = validated(RefundSerializer, request)
        result = services.refund(pk, request.user, **d)
        log_action(request, "create", "refund", result.id, {"amount": str(d["amount"])})
        return bill_response(payment.bill_id, 201)


class DailySummaryView(APIView):
    required_permission = "billing.view_payment"

    def get(self, request):
        value = request.query_params.get("date")
        day = parse_day(value) if value else timezone.localdate()
        return Response(selectors.daily_summary(day))


class PatientBillsView(generics.ListAPIView):
    serializer_class = BillSerializer
    required_permission = "billing.view_bill"

    def get_queryset(self):
        return bills().filter(patient_id=self.kwargs["patient_id"])