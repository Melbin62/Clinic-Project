from django.db import transaction

from apps.accounts import services as accounts

from .models import Doctor

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from apps.appointments import services as slot_services

from .models import DoctorLeave


@transaction.atomic
def create_doctor(user_data, password, **doctor_fields):
    user = accounts.create_staff(
        email=user_data["email"], phone=user_data["phone"],
        full_name=user_data["full_name"], password=password, role="doctor",
    )
    return Doctor.objects.create(user=user, **doctor_fields)


@transaction.atomic
def update_doctor(doctor, user_data=None, **fields):
    if user_data:
        accounts.update_profile(doctor.user, **user_data)
    for key, value in fields.items():
        setattr(doctor, key, value)
    doctor.save()
    return doctor

def assert_can_manage(user, doctor_id):
    """Admin can manage any doctor. A doctor can manage only their own."""
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    if user.has_perm("doctors.change_doctor") or doctor.user_id == user.id:
        return doctor
    raise PermissionDenied("You can manage only your own schedule.")


def generate_slots_for_doctor(user, doctor_id, date_from, date_to):
    doctor = assert_can_manage(user, doctor_id)
    schedules = list(doctor.schedules.values(
        "weekday", "start_time", "end_time", "break_start", "break_end"))
    leaves = list(doctor.leaves.filter(end_date__gte=date_from, start_date__lte=date_to)
                  .values_list("start_date", "end_date"))
    return slot_services.generate_slots(
        doctor.id, doctor.slot_minutes, schedules, date_from, date_to, leaves)


@transaction.atomic
def add_leave(doctor, start_date, end_date, reason=""):
    leave = DoctorLeave.objects.create(
        doctor=doctor, start_date=start_date, end_date=end_date, reason=reason)
    blocked = slot_services.block_free_slots(doctor.id, start_date, end_date)
    clashes = slot_services.booked_slots(doctor.id, start_date, end_date)
    appointments = slot_services.clashing_appointments(doctor.id, start_date, end_date)
    return leave, blocked, clashes, appointments

@transaction.atomic
def remove_leave(leave):
    doctor_id, start, end = leave.doctor_id, leave.start_date, leave.end_date
    leave.delete()
    others = list(DoctorLeave.objects.filter(doctor_id=doctor_id, end_date__gte=start, start_date__lte=end)
                  .values_list("start_date", "end_date"))
    return slot_services.unblock_slots(doctor_id, start, end, keep_ranges=others)

def doctor_id_for_user(user):
    return Doctor.objects.filter(user=user).values_list("id", flat=True).first()


def doctor_is_bookable(doctor_id):
    return Doctor.objects.filter(pk=doctor_id, is_available=True, user__is_active=True).exists()


def is_on_leave(doctor_id, day):
    return DoctorLeave.objects.filter(
        doctor_id=doctor_id, start_date__lte=day, end_date__gte=day).exists()