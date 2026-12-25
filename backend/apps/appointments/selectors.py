from apps.doctors.services import doctor_id_for_user

from .models import Appointment


def visible_appointments(user):
    """A doctor sees only their own appointments. Other staff see all."""
    qs = Appointment.objects.select_related("patient", "doctor__user", "slot")
    doctor_id = doctor_id_for_user(user)
    return qs.filter(doctor_id=doctor_id) if doctor_id else qs