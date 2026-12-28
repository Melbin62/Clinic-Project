from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.filters import SearchFilter

from .models import Medicine
from .serializers import MedicineSerializer

from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.clinical import services as clinical
from core.audit import log_action

from . import selectors, services
from .models import MedicineBatch, Purchase, StockMovement, Supplier
from .serializers import (AdjustSerializer, BatchSerializer, DispenseSerializer, MovementSerializer,
                          PurchaseSerializer, QueueSerializer, StockSerializer, SupplierSerializer)


class MedicineListCreateView(generics.ListCreateAPIView):
    serializer_class = MedicineSerializer
    queryset = Medicine.objects.all()
    filter_backends = [SearchFilter]
    search_fields = ["name", "generic_name"]
    required_permission = {"GET": "pharmacy.view_medicine", "POST": "pharmacy.add_medicine"}


class MedicineDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = MedicineSerializer
    queryset = Medicine.objects.all()
    http_method_names = ["get", "patch"]
    required_permission = {"GET": "pharmacy.view_medicine", "PATCH": "pharmacy.change_medicine"}
    
    
    
class BatchListCreateView(generics.ListCreateAPIView):
    serializer_class = BatchSerializer
    required_permission = {"GET": "pharmacy.view_medicinebatch", "POST": "pharmacy.add_medicinebatch"}

    def get_queryset(self):
        return MedicineBatch.objects.filter(medicine_id=self.kwargs["pk"]).select_related("medicine")

    def perform_create(self, serializer):
        medicine = get_object_or_404(Medicine, pk=self.kwargs["pk"])
        data = dict(serializer.validated_data)
        quantity = data.pop("quantity_in_stock")
        serializer.instance = services.add_batch(medicine, self.request.user, quantity, **data)
        log_action(self.request, "create", "batch", serializer.instance.id)


class StockView(generics.ListAPIView):
    serializer_class = StockSerializer
    required_permission = "pharmacy.view_medicinebatch"

    def get_queryset(self):
        return selectors.stock_levels()


class LowStockView(StockView):
    def get_queryset(self):
        return selectors.low_stock()


class ExpiringView(generics.ListAPIView):
    serializer_class = BatchSerializer
    required_permission = "pharmacy.view_medicinebatch"

    def get_queryset(self):
        days = self.request.query_params.get("days", "30")
        return selectors.expiring(min(int(days), 3650) if days.isdigit() else 30)


class AdjustView(APIView):
    required_permission = "pharmacy.manage_stock"

    def post(self, request):
        serializer = AdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        batch = services.adjust_stock(request.user, d["batch"], d["quantity"], d["movement_type"])
        log_action(request, "update", "batch", batch.id, {"change": d["quantity"]})
        return Response(BatchSerializer(batch).data)


class MovementListView(generics.ListAPIView):
    serializer_class = MovementSerializer
    queryset = StockMovement.objects.all()
    required_permission = "pharmacy.view_stockmovement"


class SupplierListCreateView(generics.ListCreateAPIView):
    serializer_class = SupplierSerializer
    queryset = Supplier.objects.all()
    required_permission = {"GET": "pharmacy.view_supplier", "POST": "pharmacy.add_supplier"}


class SupplierDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = SupplierSerializer
    queryset = Supplier.objects.all()
    http_method_names = ["get", "patch"]
    required_permission = {"GET": "pharmacy.view_supplier", "PATCH": "pharmacy.change_supplier"}


class PurchaseListCreateView(generics.ListCreateAPIView):
    serializer_class = PurchaseSerializer
    queryset = Purchase.objects.prefetch_related("items")
    required_permission = {"GET": "pharmacy.view_purchase", "POST": "pharmacy.add_purchase"}


class PurchaseDetailView(generics.RetrieveAPIView):
    serializer_class = PurchaseSerializer
    queryset = Purchase.objects.prefetch_related("items")
    required_permission = "pharmacy.view_purchase"


class ReceiveView(APIView):
    required_permission = "pharmacy.manage_stock"

    def post(self, request, pk):
        get_object_or_404(Purchase, pk=pk)
        purchase = services.receive_purchase(pk, request.user)
        log_action(request, "update", "purchase", pk, {"status": "received"})
        return Response(PurchaseSerializer(purchase).data)


class QueueView(generics.ListAPIView):
    serializer_class = QueueSerializer
    required_permission = "pharmacy.dispense_prescription"

    def get_queryset(self):
        return clinical.dispensing_queue(self.request.query_params.get("status"))


class DispenseView(APIView):
    required_permission = "pharmacy.dispense_prescription"

    def post(self, request, pk):
        serializer = DispenseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        bill = services.dispense(pk, serializer.validated_data["items"], request.user)
        log_action(request, "update", "prescription", pk, {"bill": bill.bill_number})
        return Response({"bill_number": bill.bill_number, "total": str(bill.total)})