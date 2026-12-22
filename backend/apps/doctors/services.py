from django.db import transaction

from apps.accounts import services as accounts

from .models import Doctor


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