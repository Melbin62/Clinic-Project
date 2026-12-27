from django.db import models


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