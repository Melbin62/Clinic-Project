from decimal import Decimal

from rest_framework import serializers

from .models import Bill, BillItem, Payment


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillItem
        fields = ["id", "item_type", "description", "quantity", "unit_price", "amount"]


class PaymentSerializer(serializers.ModelSerializer):
    bill_number = serializers.CharField(source="bill.bill_number", read_only=True)
    refunded = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = ["id", "bill", "bill_number", "amount", "method", "reference_number",
                  "paid_at", "refunded"]

    def get_refunded(self, obj):
        return f"{sum(r.amount for r in obj.refunds.all()):.2f}"


class BillSerializer(serializers.ModelSerializer):
    items = ItemSerializer(many=True)
    payments = PaymentSerializer(many=True)
    patient_name = serializers.SerializerMethodField()
    patient_code = serializers.CharField(source="patient.patient_code")
    balance = serializers.SerializerMethodField()

    class Meta:
        model = Bill
        fields = ["id", "bill_number", "bill_type", "patient", "patient_name", "patient_code",
                  "appointment", "subtotal", "discount", "tax", "total", "paid_amount", "balance",
                  "status", "created_at", "items", "payments"]

    def get_patient_name(self, obj):
        return f"{obj.patient.first_name} {obj.patient.last_name}"

    def get_balance(self, obj):
        return "0.00" if obj.status == "cancelled" else f"{obj.total - obj.paid_amount:.2f}"


def money(minimum="0", **kwargs):
    return serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal(minimum), **kwargs)


class LineSerializer(serializers.Serializer):
    item_type = serializers.ChoiceField(choices=["procedure", "test"])
    description = serializers.CharField(max_length=200)
    quantity = serializers.IntegerField(min_value=1, max_value=1000)
    unit_price = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=Decimal("0"))


class CreateBillSerializer(serializers.Serializer):
    appointment = serializers.IntegerField()
    include_consultation = serializers.BooleanField(default=True)
    items = LineSerializer(many=True, required=False)
    discount = money(default=Decimal("0"))


class UpdateBillSerializer(serializers.Serializer):
    items = LineSerializer(many=True, required=False)
    discount = money(required=False)


class PaySerializer(serializers.Serializer):
    amount = money("0.01")
    method = serializers.ChoiceField(choices=["cash", "upi", "card"])
    reference_number = serializers.CharField(max_length=50, required=False, allow_blank=True)


class RefundSerializer(serializers.Serializer):
    amount = money("0.01")
    reason = serializers.CharField(max_length=255)