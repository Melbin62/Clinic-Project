from rest_framework import serializers

from django.utils import timezone

from apps.clinical.serializers import PrescriptionSerializer

from . import services
from .models import MedicineBatch, Purchase, PurchaseItem, StockMovement, Supplier, Medicine


class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = ["id", "name", "generic_name", "form", "strength", "unit_price", "reorder_level", "is_active"]
        
def future_date(value):
    if value < timezone.localdate():
        raise serializers.ValidationError("This date has already passed.")
    return value


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ["id", "name", "contact_person", "phone", "email", "address"]


class BatchSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField(source="quantity_in_stock", min_value=1)
    medicine_name = serializers.CharField(source="medicine.__str__", read_only=True)
    expiry_date = serializers.DateField(validators=[future_date])

    class Meta:
        model = MedicineBatch
        fields = ["id", "medicine", "medicine_name", "batch_number", "expiry_date",
                  "quantity", "purchase_price"]
        read_only_fields = ["medicine"]
        validators = []


class StockSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    strength = serializers.CharField()
    reorder_level = serializers.IntegerField()
    stock = serializers.IntegerField()


class MovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = ["id", "batch", "movement_type", "quantity", "reference_type",
                  "reference_id", "performed_by", "created_at"]


class AdjustSerializer(serializers.Serializer):
    batch = serializers.IntegerField()
    quantity = serializers.IntegerField()
    movement_type = serializers.ChoiceField(choices=["adjustment", "wastage"])

    def validate(self, attrs):
        q = attrs["quantity"]
        if q == 0 or (attrs["movement_type"] == "wastage" and q > 0):
            raise serializers.ValidationError(
                {"quantity": ["Use a non-zero number. Wastage must be negative."]})
        return attrs


class PurchaseItemSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField(min_value=1)
    expiry_date = serializers.DateField(validators=[future_date])

    class Meta:
        model = PurchaseItem
        fields = ["medicine", "batch_number", "expiry_date", "quantity", "unit_cost"]


class PurchaseSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True, allow_empty=False)

    class Meta:
        model = Purchase
        fields = ["id", "supplier", "invoice_number", "purchase_date", "total_amount", "status", "items"]
        read_only_fields = ["total_amount", "status"]

    def create(self, validated_data):
        return services.create_purchase(**validated_data)


class QueueSerializer(PrescriptionSerializer):
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.CharField(source="consultation.doctor.user.full_name", read_only=True)

    class Meta(PrescriptionSerializer.Meta):
        fields = PrescriptionSerializer.Meta.fields + ["patient_name", "doctor_name"]

    def get_patient_name(self, obj):
        p = obj.consultation.appointment.patient
        return f"{p.first_name} {p.last_name} ({p.patient_code})"


class DispenseRowSerializer(serializers.Serializer):
    item = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class DispenseSerializer(serializers.Serializer):
    items = DispenseRowSerializer(many=True, allow_empty=False)