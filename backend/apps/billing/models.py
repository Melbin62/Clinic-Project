from django.conf import settings
from django.db import models


class Bill(models.Model):
    TYPES = [("clinic", "Clinic"), ("pharmacy", "Pharmacy")]
    STATUSES = [(s, s.replace("_", " ").title()) for s in
                ["pending", "partially_paid", "paid", "partially_refunded", "refunded", "cancelled"]]

    bill_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    bill_type = models.CharField(max_length=10, choices=TYPES)
    patient = models.ForeignKey("patients.Patient", on_delete=models.PROTECT, related_name="bills")
    appointment = models.ForeignKey("appointments.Appointment", null=True, blank=True,
                                    on_delete=models.PROTECT, related_name="bills")
    prescription = models.ForeignKey("clinical.Prescription", null=True, blank=True,
                                     on_delete=models.PROTECT, related_name="bills")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUSES, default="pending")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]
        permissions = [
            ("record_payment", "Can record payments"),
            ("approve_refund", "Can approve refunds"),
            ("cancel_bill", "Can cancel bills"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["appointment", "bill_type"], name="one_bill_per_type",
                condition=models.Q(appointment__isnull=False) & ~models.Q(status="cancelled")),
        ]


class BillItem(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name="items")
    item_type = models.CharField(max_length=15, choices=[
        (t, t.title()) for t in ["consultation", "procedure", "test", "medicine"]])
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    prescription_item = models.ForeignKey("clinical.PrescriptionItem", null=True, blank=True,
                                          on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    
class Payment(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=5, choices=[("cash", "Cash"), ("upi", "UPI"), ("card", "Card")])
    reference_number = models.CharField(max_length=50, blank=True)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    paid_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]


class Refund(models.Model):
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name="refunds")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.CharField(max_length=255)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)