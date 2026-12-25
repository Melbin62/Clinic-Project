from django.db import transaction
from django.utils import timezone


def _prepare(data):
    data = dict(data)
    age = data.pop("age_years", None)
    if age is not None and "date_of_birth" not in data:
        today = timezone.localdate()
        data["date_of_birth"] = today.replace(year=today.year - age, day=min(today.day, 28)) \
            if today.month == 2 else today.replace(year=today.year - age)
        data["dob_is_estimated"] = True
    elif "date_of_birth" in data:
        data["dob_is_estimated"] = False

    number = data.pop("national_id_number", None)
    if number is not None:
        data["national_id_last4"] = number.strip()[-4:]

    if data.pop("consent", False):
        data["consent_accepted_at"] = timezone.now()
    return data


@transaction.atomic
def create_patient(**data):
    from .models import Patient

    patient = Patient.objects.create(**_prepare(data))
    patient.patient_code = f"P{patient.pk:06d}"
    patient.save(update_fields=["patient_code"])
    return patient


@transaction.atomic
def update_patient(patient, **data):
    data = _prepare(data)
    if patient.consent_accepted_at:
        data.pop("consent_accepted_at", None)  # keep the first consent time
    for key, value in data.items():
        setattr(patient, key, value)
    patient.save()
    return patient

def patient_is_active(patient_id):
    from .models import Patient

    return Patient.objects.filter(pk=patient_id, is_active=True).exists()