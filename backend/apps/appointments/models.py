from django.db import models

# Create your models here.
from django.db import models


class AppointmentSlot(models.Model):
    STATUSES = [("available", "Available"), ("booked", "Booked"), ("blocked", "Blocked")]

    doctor = models.ForeignKey("doctors.Doctor", on_delete=models.PROTECT, related_name="slots")
    slot_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    status = models.CharField(max_length=10, choices=STATUSES, default="available")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["slot_date", "start_time"]
        constraints = [
            models.UniqueConstraint(fields=["doctor", "slot_date", "start_time"], name="unique_doctor_slot"),
        ]
        indexes = [models.Index(fields=["doctor", "slot_date"])]