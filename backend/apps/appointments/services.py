from datetime import datetime, timedelta

from django.db import transaction

from core.exceptions import Conflict

from .models import AppointmentSlot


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