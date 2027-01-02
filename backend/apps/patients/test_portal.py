from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role
from apps.appointments.models import Appointment, AppointmentSlot
from apps.doctors import services as doctor_services
from apps.doctors.models import Department

from . import services
from .models import Patient

User = get_user_model()
PASSWORD = "Clinic#Pass2027"
PERSON = {
    "title": "Mr", "first_name": "Ravi", "last_name": "Kumar", "gender": "male",
    "marital_status": "single", "date_of_birth": "1990-01-01", "phone": "9876543210",
    "address": "x", "pin_code": "682001", "state": "Kerala", "city": "Kochi", "locality": "Edappally",
}


class PortalTests(APITestCase):
    def setUp(self):
        cache.clear()  # reset rate limits
        call_command("seed_roles", verbosity=0)

    def register(self):
        body = {**PERSON, "email": "ravi@example.com", "password": PASSWORD, "consent": True}
        self.assertEqual(self.client.post("/api/auth/register/", body, format="json").status_code, 201)
        user = User.objects.get(email="ravi@example.com")
        self.client.force_authenticate(user)
        return user

    def existing_record(self, **changes):
        data = {**PERSON, "date_of_birth": date(1990, 1, 1), **changes}
        return services.create_patient(**data)

    def other_appointment(self):
        doctor = doctor_services.create_doctor(
            {"email": "d@example.com", "phone": "2000000001", "full_name": "Doc"}, PASSWORD,
            department=Department.objects.create(name="General"),
            registration_number="R1", consultation_fee=500)
        other = self.existing_record(first_name="Anu", phone="9000000000", date_of_birth=date(1980, 1, 1))
        tomorrow = timezone.localdate() + timedelta(days=1)
        appointment = Appointment.objects.create(
            patient=other, doctor=doctor, appointment_date=tomorrow, source="phone")
        slot = AppointmentSlot.objects.create(
            doctor=doctor, slot_date=tomorrow, start_time=time(10), end_time=time(10, 30))
        return appointment, slot

    def test_register_creates_record(self):
        self.register()
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 200)

    def test_existing_record_is_not_auto_linked(self):
        self.existing_record()
        self.register()
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 403)
        self.assertEqual(Patient.objects.count(), 1)

    def test_reception_links_account(self):
        patient = self.existing_record()
        user = self.register()
        desk = User.objects.create_user(
            email="r@example.com", phone="1000000001", full_name="Desk", password=PASSWORD)
        assign_role(desk, "receptionist")
        self.client.force_authenticate(desk)
        response = self.client.post(
            f"/api/patients/{patient.id}/link-account/", {"email": user.email}, format="json")
        self.assertEqual(response.status_code, 200)
        self.client.force_authenticate(user)
        self.assertEqual(self.client.get("/api/me/profile/").status_code, 200)

    def test_patient_sees_only_own_appointments(self):
        _, slot = self.other_appointment()
        self.register()
        self.client.post("/api/me/appointments/", {"slot": slot.id}, format="json")
        self.assertEqual(self.client.get("/api/me/appointments/").data["count"], 1)

    def test_cannot_cancel_someone_elses_appointment(self):
        appointment, _ = self.other_appointment()
        self.register()
        url = f"/api/me/appointments/{appointment.id}/cancel/"
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_patient_cannot_use_staff_endpoints(self):
        self.register()
        self.assertEqual(self.client.get("/api/patients/").status_code, 403)

    def test_change_needs_current_password(self):
        self.register()
        response = self.client.post("/api/auth/password/change/", {
            "current_password": "wrong", "new_password": "Another#Pass2027"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_password_reset(self):
        user = self.register()
        self.client.force_authenticate(None)
        self.client.post("/api/auth/password/reset/", {"email": user.email}, format="json")
        uid, token = mail.outbox[0].body.split("?uid=")[1].split("&token=")
        response = self.client.post("/api/auth/password/reset/confirm/", {
            "uid": uid, "token": token, "new_password": "Another#Pass2027"}, format="json")
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password("Another#Pass2027"))