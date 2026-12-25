from django.db import models

from django.conf import settings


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
        
class Appointment(models.Model):
    SOURCES = [("online", "Online"), ("phone", "Phone"), ("walk_in", "Walk-in")]
    STATUSES = [
        ("booked", "Booked"), ("confirmed", "Confirmed"), ("checked_in", "Checked in"),
        ("in_consultation", "In consultation"), ("completed", "Completed"),
        ("cancelled", "Cancelled"), ("no_show", "No show"),
    ]

    patient = models.ForeignKey("patients.Patient", on_delete=models.PROTECT, related_name="appointments")
    doctor = models.ForeignKey("doctors.Doctor", on_delete=models.PROTECT, related_name="appointments")
    slot = models.ForeignKey(AppointmentSlot, null=True, blank=True, on_delete=models.PROTECT,
                             related_name="appointments")  # empty for walk-ins
    appointment_date = models.DateField()
    source = models.CharField(max_length=10, choices=SOURCES)
    token_number = models.PositiveIntegerField(null=True, blank=True)
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="booked")
    checked_in_at = models.DateTimeField(null=True, blank=True)
    cancelled_reason = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["appointment_date", "id"]
        permissions = [
            ("confirm_appointment", "Can confirm appointments"),
            ("checkin_appointment", "Can check in appointments"),
            ("mark_no_show", "Can mark no-show"),
            ("start_consultation", "Can start a consultation"),
            ("complete_appointment", "Can complete an appointment"),
        ]
        constraints = [
            # A cancelled or no-show appointment no longer blocks the slot
            models.UniqueConstraint(
                fields=["slot"], name="one_active_appointment_per_slot",
                condition=models.Q(slot__isnull=False) & ~models.Q(status__in=["cancelled", "no_show"]),
            ),
            models.UniqueConstraint(
                fields=["doctor", "appointment_date", "token_number"], name="unique_daily_token",
                condition=models.Q(token_number__isnull=False),
            ),
        ]
        indexes = [
            models.Index(fields=["doctor", "status"]),
            models.Index(fields=["doctor", "appointment_date"]),
        ]