from django.db import models
from django.conf import settings


class Medicine(models.Model):
    FORMS = [(f, f.title()) for f in ["tablet", "capsule", "syrup", "injection", "ointment", "drops", "other"]]

    name = models.CharField(max_length=150)
    generic_name = models.CharField(max_length=150, blank=True)
    form = models.CharField(max_length=20, choices=FORMS)
    strength = models.CharField(max_length=50, blank=True)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    reorder_level = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        permissions = [
            ("dispense_prescription", "Can dispense prescriptions"),
            ("manage_stock", "Can manage stock"),
        ]
        constraints = [
            models.UniqueConstraint(fields=["name", "form", "strength"], name="unique_medicine"),
        ]

    def __str__(self):
        return f"{self.name} {self.strength}".strip()
    
    
class Base(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Supplier(Base):
    name = models.CharField(max_length=150, unique=True)
    contact_person = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]


class MedicineBatch(Base):
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT, related_name="batches")
    batch_number = models.CharField(max_length=50)
    expiry_date = models.DateField(db_index=True)
    quantity_in_stock = models.PositiveIntegerField(default=0)
    purchase_price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ["expiry_date", "id"]
        constraints = [models.UniqueConstraint(fields=["medicine", "batch_number"], name="unique_medicine_batch")]


class StockMovement(Base):
    TYPES = [(t, t.title()) for t in ["purchase", "dispense", "adjustment", "wastage"]]

    batch = models.ForeignKey(MedicineBatch, on_delete=models.PROTECT, related_name="movements")
    movement_type = models.CharField(max_length=15, choices=TYPES)
    quantity = models.IntegerField()  # positive adds stock, negative removes it
    reference_type = models.CharField(max_length=20)
    reference_id = models.PositiveIntegerField(null=True, blank=True)
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-id"]


class Purchase(Base):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchases")
    invoice_number = models.CharField(max_length=50)
    purchase_date = models.DateField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=10, default="ordered",
                              choices=[("ordered", "Ordered"), ("received", "Received")])

    class Meta:
        ordering = ["-id"]
        constraints = [models.UniqueConstraint(fields=["supplier", "invoice_number"], name="unique_invoice")]


class PurchaseItem(Base):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="items")
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT, related_name="+")
    batch_number = models.CharField(max_length=50)
    expiry_date = models.DateField()
    quantity = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=8, decimal_places=2)