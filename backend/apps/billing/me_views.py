from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView

from apps.patients.permissions import IsPatient
from core.audit import log_action

from .receipt import build_receipt
from .serializers import BillSerializer
from .views import bills


class MyBillsView(generics.ListAPIView):
    serializer_class = BillSerializer
    permission_classes = [IsPatient]

    def get_queryset(self):
        return bills().filter(patient=self.request.patient)


class MyReceiptView(APIView):
    permission_classes = [IsPatient]

    def get(self, request, pk):
        bill = get_object_or_404(bills(), pk=pk, patient=request.patient)
        if not bill.payments.all():
            raise ValidationError({"detail": "No payment recorded yet."})
        log_action(request, "view", "receipt", pk)
        response = HttpResponse(build_receipt(bill), content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{bill.bill_number}.pdf"'
        return response