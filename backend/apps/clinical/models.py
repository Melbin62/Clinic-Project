import uuid

from django.conf import settings
from django.db import models


def document_path(instance, filename):
    ext = filename.rsplit(".", 1)[-1].lower()
    return f"documents/{instance.patient_id}/{uuid.uuid4().hex}.{ext}"


class Base(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Vitals(Base):
    appointment = models.ForeignKey("appointments.Appointment", on_delete=models.PROTECT, related_name="vitals")
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    bp_systolic = models.PositiveSmallIntegerField(null=True, blank=True)
    bp_diastolic = models.PositiveSmallIntegerField(null=True, blank=True)
    pulse = models.PositiveSmallIntegerField(null=True, blank=True)
    temperature = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    height_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    spo2 = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["-id"]
        verbose_name_plural = "vitals"


class Consultation(Base):
    appointment = models.OneToOneField("appointments.Appointment", on_delete=models.PROTECT,
                                       related_name="consultation")
    doctor = models.ForeignKey("doctors.Doctor", on_delete=models.PROTECT, related_name="consultations")
    symptoms = models.TextField()
    diagnosis = models.TextField()
    advice = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-id"]
        permissions = [("write_consultation", "Can write consultation notes")]


class Prescription(Base):
    STATUSES = [("pending", "Pending"), ("partially_dispensed", "Partially dispensed"),
                ("dispensed", "Dispensed")]

    consultation = models.OneToOneField(Consultation, on_delete=models.PROTECT, related_name="prescription")
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="pending")

    class Meta:
        ordering = ["-id"]
        permissions = [("write_prescription", "Can write prescriptions")]


class PrescriptionItem(Base):
    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name="items")
    medicine = models.ForeignKey("pharmacy.Medicine", on_delete=models.PROTECT, related_name="+")
    dosage = models.CharField(max_length=50)
    frequency = models.CharField(max_length=50)
    duration_days = models.PositiveSmallIntegerField()
    quantity = models.PositiveIntegerField()
    quantity_dispensed = models.PositiveIntegerField(default=0)
    instructions = models.CharField(max_length=200, blank=True)


class Document(Base):
    TYPES = [("lab_report", "Lab report"), ("scan", "Scan"), ("other", "Other")]

    patient = models.ForeignKey("patients.Patient", on_delete=models.PROTECT, related_name="documents")
    consultation = models.ForeignKey(Consultation, null=True, blank=True, on_delete=models.PROTECT,
                                     related_name="documents")
    file = models.FileField(upload_to=document_path)
    document_type = models.CharField(max_length=20, choices=TYPES)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-id"]