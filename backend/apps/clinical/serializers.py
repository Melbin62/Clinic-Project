from rest_framework import serializers

from apps.pharmacy import services as pharmacy

from .models import Consultation, Document, Prescription, PrescriptionItem, Vitals

MAX_SIZE = 5 * 1024 * 1024
SIGNATURES = {"pdf": b"%PDF", "png": b"\x89PNG", "jpg": b"\xff\xd8\xff", "jpeg": b"\xff\xd8\xff"}
LIMITS = {"bp_systolic": (50, 260), "bp_diastolic": (30, 160), "pulse": (30, 250),
          "temperature": (90, 110), "weight_kg": (0.5, 400), "height_cm": (30, 250), "spo2": (50, 100)}


class VitalsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vitals
        fields = ["id", "appointment", *LIMITS, "created_at"]
        read_only_fields = ["appointment", "created_at"]

    def validate(self, attrs):
        errors = {}
        for key, (low, high) in LIMITS.items():
            value = attrs.get(key)
            if value is not None and not low <= value <= high:
                errors[key] = [f"Must be between {low} and {high}."]
        if errors:
            raise serializers.ValidationError(errors)
        if not self.instance and not any(v is not None for v in attrs.values()):
            raise serializers.ValidationError({"detail": ["Enter at least one reading."]})
        return attrs


class ConsultationSerializer(serializers.ModelSerializer):
    prescription = serializers.SerializerMethodField()

    class Meta:
        model = Consultation
        fields = ["id", "appointment", "doctor", "symptoms", "diagnosis", "advice",
                  "follow_up_date", "created_at", "prescription"]
        read_only_fields = ["appointment", "doctor", "created_at"]

    def get_prescription(self, obj):
        prescription = getattr(obj, "prescription", None)
        return prescription.id if prescription else None


class ItemSerializer(serializers.ModelSerializer):
    medicine = serializers.IntegerField(source="medicine_id")
    medicine_name = serializers.SerializerMethodField()
    duration_days = serializers.IntegerField(min_value=1, max_value=365)
    quantity = serializers.IntegerField(min_value=1)

    class Meta:
        model = PrescriptionItem
        fields = ["id", "medicine", "medicine_name", "dosage", "frequency", "duration_days",
                  "quantity", "quantity_dispensed", "instructions"]
        read_only_fields = ["quantity_dispensed"]

    def get_medicine_name(self, obj):
        return str(obj.medicine)


class PrescriptionSerializer(serializers.ModelSerializer):
    items = ItemSerializer(many=True)

    class Meta:
        model = Prescription
        fields = ["id", "consultation", "notes", "status", "items", "created_at"]
        read_only_fields = ["consultation", "status", "created_at"]

    def validate_items(self, items):
        ids = [i["medicine_id"] for i in items]
        if not ids:
            raise serializers.ValidationError("Add at least one medicine.")
        if set(ids) - pharmacy.active_medicine_ids(ids):
            raise serializers.ValidationError("Unknown or inactive medicine.")
        return items


class DocumentSerializer(serializers.ModelSerializer):
    file = serializers.FileField(write_only=True)

    class Meta:
        model = Document
        fields = ["id", "consultation", "file", "document_type", "created_at"]
        read_only_fields = ["created_at"]

    def validate_file(self, f):
        ext = f.name.rsplit(".", 1)[-1].lower()
        head = f.read(4)
        f.seek(0)
        if ext not in SIGNATURES or not head.startswith(SIGNATURES[ext]):
            raise serializers.ValidationError("Only real PDF, JPG or PNG files are allowed.")
        if f.size > MAX_SIZE:
            raise serializers.ValidationError("Maximum size is 5 MB.")
        return f