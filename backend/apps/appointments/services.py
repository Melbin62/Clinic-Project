from datetime import datetime, timedelta

from django.db import IntegrityError, transaction
from django.db.models import Max
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from core.exceptions import Conflict

from .models import Appointment, AppointmentSlot


def generate_slots(doctor_id, slot_minutes, schedules, date_from, date_to, leaves):
    """schedules: list of dicts (weekday, start_time, end_time, break_start, break_end).
    leaves: list of (start_date, end_date). Safe to run again: existing slots are kept."""
    by_weekday = {s["weekday"]: s for s in schedules}
    step = timedelta(minutes=slot_minutes)
    new_slots = []

    day = date_from
    while day <= date_to:
        schedule = by_weekday.get(day.weekday())
        if schedule:
            status = "blocked" if any(a <= day <= b for a, b in leaves) else "available"
            current = datetime.combine(day, schedule["start_time"])
            end = datetime.combine(day, schedule["end_time"])
            b_start = datetime.combine(day, schedule["break_start"]) if schedule["break_start"] else None
            b_end = datetime.combine(day, schedule["break_end"]) if schedule["break_end"] else None
            while current + step <= end:
                nxt = current + step
                in_break = b_start and current < b_end and nxt > b_start
                if not in_break:
                    new_slots.append(AppointmentSlot(
                        doctor_id=doctor_id, slot_date=day,
                        start_time=current.time(), end_time=nxt.time(), status=status,
                    ))
                current = nxt
        day += timedelta(days=1)

    in_range = AppointmentSlot.objects.filter(doctor_id=doctor_id, slot_date__range=(date_from, date_to))
    before = in_range.count()
    AppointmentSlot.objects.bulk_create(new_slots, ignore_conflicts=True)
    return in_range.count() - before


def block_free_slots(doctor_id, start, end):
    return AppointmentSlot.objects.filter(
        doctor_id=doctor_id, slot_date__range=(start, end), status="available"
    ).update(status="blocked")


def unblock_slots(doctor_id, start, end, keep_ranges=()):
    """Free blocked slots in the range, except days covered by another leave."""
    qs = AppointmentSlot.objects.filter(doctor_id=doctor_id, slot_date__range=(start, end), status="blocked")
    for a, b in keep_ranges:
        qs = qs.exclude(slot_date__range=(a, b))
    return qs.update(status="available")


def booked_slots(doctor_id, start, end):
    return list(
        AppointmentSlot.objects.filter(doctor_id=doctor_id, slot_date__range=(start, end), status="booked")
        .values("id", "slot_date", "start_time", "end_time")
    )


@transaction.atomic
def block_slot(slot_id):
    slot = AppointmentSlot.objects.select_for_update().get(pk=slot_id)
    if slot.status == "booked":
        raise Conflict("This slot already has an appointment.")
    slot.status = "blocked"
    slot.save(update_fields=["status", "updated_at"])
    return slot

def clashing_appointments(doctor_id, start, end):
    return list(
        Appointment.objects.filter(
            doctor_id=doctor_id, appointment_date__range=(start, end),
            status__in=["booked", "confirmed", "checked_in"],
        ).values("id", "appointment_date", "status", "slot__start_time",
                 "patient__first_name", "patient__last_name")
    )


# ---- helpers (other apps are imported inside functions to avoid circular imports) ----

def _check_bookable(slot):
    from apps.doctors import services as doctors

    if slot is None:
        raise ValidationError({"slot": ["Slot not found."]})
    if slot.status != "available":
        raise Conflict("This slot is not available.")
    now = timezone.localtime()
    if (slot.slot_date, slot.start_time) < (now.date(), now.time()):
        raise ValidationError({"slot": ["This slot is in the past."]})
    if not doctors.doctor_is_bookable(slot.doctor_id):
        raise Conflict("This doctor is not available.")


def _release_slot(slot):
    """Free a slot. If the doctor is on leave that day, block it instead."""
    from apps.doctors import services as doctors

    slot.status = "blocked" if doctors.is_on_leave(slot.doctor_id, slot.slot_date) else "available"
    slot.save(update_fields=["status", "updated_at"])


def _lock(appointment_id):
    return Appointment.objects.select_for_update().get(pk=appointment_id)


def _move(appointment, allowed_from, new_status):
    if appointment.status not in allowed_from:
        raise Conflict(f"An appointment that is {appointment.status} cannot do this.")
    appointment.status = new_status


def _release_slot_of(appointment):
    if appointment.slot_id:
        slot = AppointmentSlot.objects.select_for_update().get(pk=appointment.slot_id)
        _release_slot(slot)


# ---- booking ----

@transaction.atomic
def book_appointment(patient_id, slot_id, source, reason, user):
    slot = AppointmentSlot.objects.select_for_update().filter(pk=slot_id).first()
    _check_bookable(slot)
    slot.status = "booked"
    slot.save(update_fields=["status", "updated_at"])
    try:
        with transaction.atomic():
            return Appointment.objects.create(
                patient_id=patient_id, doctor_id=slot.doctor_id, slot=slot,
                appointment_date=slot.slot_date, source=source, reason=reason, created_by=user)
    except IntegrityError:  # the database is the last line of defence
        raise Conflict("This slot is already booked.")


@transaction.atomic
def reschedule(appointment_id, new_slot_id):
    appointment = _lock(appointment_id)
    if appointment.status not in ("booked", "confirmed"):
        raise Conflict(f"An appointment that is {appointment.status} cannot be rescheduled.")
    if appointment.slot_id == new_slot_id:
        raise ValidationError({"slot": ["Choose a different slot."]})

    ids = sorted({appointment.slot_id, new_slot_id})  # fixed lock order avoids deadlocks
    slots = {s.pk: s for s in AppointmentSlot.objects.select_for_update().filter(pk__in=ids).order_by("pk")}
    new_slot = slots.get(new_slot_id)
    _check_bookable(new_slot)

    _release_slot(slots[appointment.slot_id])
    new_slot.status = "booked"
    new_slot.save(update_fields=["status", "updated_at"])
    appointment.slot = new_slot
    appointment.doctor_id = new_slot.doctor_id
    appointment.appointment_date = new_slot.slot_date
    appointment.save()
    return appointment


@transaction.atomic
def create_walk_in(patient_id, doctor_id, reason, user):
    from apps.doctors import services as doctors

    today = timezone.localdate()
    if not doctors.doctor_is_bookable(doctor_id):
        raise ValidationError({"doctor": ["This doctor is not available."]})
    if doctors.is_on_leave(doctor_id, today):
        raise Conflict("This doctor is on leave today.")

    for _ in range(5):  # retry if two walk-ins ask for the same token at once
        try:
            with transaction.atomic():
                last = Appointment.objects.filter(
                    doctor_id=doctor_id, appointment_date=today).aggregate(m=Max("token_number"))["m"] or 0
                return Appointment.objects.create(
                    patient_id=patient_id, doctor_id=doctor_id, appointment_date=today,
                    source="walk_in", token_number=last + 1, reason=reason, status="checked_in",
                    checked_in_at=timezone.now(), created_by=user)
        except IntegrityError:
            continue
    raise Conflict("Could not issue a token. Try again.")


# ---- status changes ----

@transaction.atomic
def confirm(appointment_id):
    appointment = _lock(appointment_id)
    _move(appointment, ["booked"], "confirmed")
    appointment.save(update_fields=["status", "updated_at"])
    return appointment


@transaction.atomic
def check_in(appointment_id):
    appointment = _lock(appointment_id)
    _move(appointment, ["booked", "confirmed"], "checked_in")
    if appointment.appointment_date != timezone.localdate():
        raise ValidationError({"detail": "Check-in is possible only on the appointment date."})
    appointment.checked_in_at = timezone.now()
    appointment.save(update_fields=["status", "checked_in_at", "updated_at"])
    return appointment


@transaction.atomic
def start(appointment_id):
    appointment = _lock(appointment_id)
    _move(appointment, ["checked_in"], "in_consultation")
    appointment.save(update_fields=["status", "updated_at"])
    return appointment


@transaction.atomic
def complete(appointment_id):
    from apps.clinical import services as clinical

    appointment = _lock(appointment_id)
    _move(appointment, ["in_consultation"], "completed")
    if not clinical.has_consultation(appointment.pk):
        raise Conflict("Write the consultation notes before completing.")
    appointment.save(update_fields=["status", "updated_at"])
    return appointment


@transaction.atomic
def mark_no_show(appointment_id):
    appointment = _lock(appointment_id)
    _move(appointment, ["booked", "confirmed"], "no_show")
    if appointment.appointment_date > timezone.localdate():
        raise ValidationError({"detail": "Cannot mark no-show before the appointment date."})
    appointment.save(update_fields=["status", "updated_at"])
    _release_slot_of(appointment)
    return appointment


@transaction.atomic
def cancel(appointment_id, reason=""):
    appointment = _lock(appointment_id)
    _move(appointment, ["booked", "confirmed"], "cancelled")
    appointment.cancelled_reason = reason
    appointment.save(update_fields=["status", "cancelled_reason", "updated_at"])
    _release_slot_of(appointment)
    return appointment

def get_visible(user, appointment_id):
    from django.shortcuts import get_object_or_404

    from .selectors import visible_appointments

    return get_object_or_404(visible_appointments(user), pk=appointment_id)

@transaction.atomic
def book_online(patient_id, slot_id, reason, user):
    upcoming = Appointment.objects.filter(
        patient_id=patient_id, appointment_date__gte=timezone.localdate(),
        status__in=["booked", "confirmed"]).count()
    if upcoming >= 3:
        raise Conflict("You already have 3 upcoming appointments.")
    return book_appointment(patient_id, slot_id, "online", reason, user)