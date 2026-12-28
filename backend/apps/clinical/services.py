from django.db import IntegrityError, transaction
from rest_framework.exceptions import PermissionDenied

from apps.appointments import services as appointments
from apps.doctors import services as doctors
from core.exceptions import Conflict

from .models import Consultation, Prescription, PrescriptionItem, Vitals


def has_consultation(appointment_id):
    return Consultation.objects.filter(appointment_id=appointment_id).exists()


def assert_author(user, doctor_id):
    if doctors.doctor_id_for_user(user) != doctor_id:
        raise PermissionDenied("Only the treating doctor can do this.")


def record_vitals(user, appointment_id, data):
    appointment = appointments.get_visible(user, appointment_id)
    if appointment.status not in ("checked_in", "in_consultation"):
        raise Conflict("Vitals can be recorded only after check-in.")
    return Vitals.objects.create(appointment=appointment, recorded_by=user, **data)


@transaction.atomic
def create_consultation(user, appointment_id, data):
    appointment = appointments.get_visible(user, appointment_id)
    assert_author(user, appointment.doctor_id)
    if appointment.status != "in_consultation":
        raise Conflict("Start the consultation first.")
    try:
        with transaction.atomic():
            return Consultation.objects.create(
                appointment=appointment, doctor_id=appointment.doctor_id, **data)
    except IntegrityError:
        raise Conflict("Notes already exist for this appointment.")


def _add_items(prescription, items):
    PrescriptionItem.objects.bulk_create(
        [PrescriptionItem(prescription=prescription, **item) for item in items])


@transaction.atomic
def create_prescription(user, consultation, items, notes=""):
    assert_author(user, consultation.doctor_id)
    try:
        with transaction.atomic():
            prescription = Prescription.objects.create(consultation=consultation, notes=notes)
    except IntegrityError:
        raise Conflict("This consultation already has a prescription.")
    _add_items(prescription, items)
    return prescription


@transaction.atomic
def update_prescription(user, prescription_id, items=None, notes=None):
    prescription = Prescription.objects.select_for_update().get(pk=prescription_id)
    assert_author(user, prescription.consultation.doctor_id)
    if prescription.status != "pending":
        raise Conflict("Dispensing has started, so this cannot be edited.")
    if notes is not None:
        prescription.notes = notes
        prescription.save(update_fields=["notes", "updated_at"])
    if items is not None:
        prescription.items.all().delete()
        _add_items(prescription, items)
    return prescription

def dispensing_queue(status=None):
    statuses = [status] if status and status != "pending" else ["pending", "partially_dispensed"]
    return (Prescription.objects.filter(status__in=statuses)
            .select_related("consultation__appointment__patient", "consultation__doctor__user")
            .prefetch_related("items__medicine").order_by("id"))


def lock_for_dispensing(prescription_id):
    """Call only inside a transaction."""
    from django.shortcuts import get_object_or_404

    return get_object_or_404(Prescription.objects.select_for_update(), pk=prescription_id)


def record_dispensed(prescription, quantities):
    """quantities: {item object: quantity}"""
    for item, quantity in quantities.items():
        item.quantity_dispensed += quantity
        item.save(update_fields=["quantity_dispensed", "updated_at"])
    done = all(i.quantity_dispensed >= i.quantity for i in prescription.items.all())
    prescription.status = "dispensed" if done else "partially_dispensed"
    prescription.save(update_fields=["status", "updated_at"])