from django.test import TestCase

# Create your tests here.
from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role
from apps.doctors import services as doctor_services
from apps.doctors.models import Department

from .models import AppointmentSlot, Appointment


from django.db import IntegrityError, transaction

from apps.patients import services as patient_services
from apps.clinical.models import Consultation


User = get_user_model()


def next_monday():
    today = timezone.localdate()
    return today + timedelta(days=(7 - today.weekday()) % 7 or 7)


class SlotTests(APITestCase):
    def setUp(self):
        call_command("seed_roles", verbosity=0)
        self.admin = User.objects.create_user(email="a@example.com", phone="1111111111",
                                              full_name="Admin", password="StrongPass123")
        assign_role(self.admin, "admin")
        dept = Department.objects.create(name="General")
        self.doctor = self.make_doctor("d1@example.com", "2222222222", "R1", dept)
        self.other = self.make_doctor("d2@example.com", "3333333333", "R2", dept)
        self.monday = next_monday()

    def make_doctor(self, email, phone, reg, dept):
        return doctor_services.create_doctor(
            {"email": email, "phone": phone, "full_name": "Doc " + reg}, "StrongPass123",
            department=dept, registration_number=reg, consultation_fee=500, slot_minutes=30)

    def add_schedule(self, doctor):
        return self.client.post(f"/api/doctors/{doctor.id}/schedules/", {
            "weekday": 0, "start_time": "09:00", "end_time": "12:00",
            "break_start": "10:00", "break_end": "10:30"}, format="json")

    def generate(self, doctor):
        return self.client.post("/api/slots/generate/", {
            "doctor": doctor.id, "date_from": str(self.monday), "date_to": str(self.monday)}, format="json")

    def test_slots_skip_the_break_and_are_not_duplicated(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.add_schedule(self.doctor).status_code, 201)
        self.assertEqual(self.generate(self.doctor).data["created"], 5)  # 9:00 9:30 10:30 11:00 11:30
        self.assertEqual(self.generate(self.doctor).data["created"], 0)
        self.assertEqual(AppointmentSlot.objects.count(), 5)

    def test_leave_blocks_free_slots_and_lists_booked_ones(self):
        self.client.force_authenticate(self.admin)
        self.add_schedule(self.doctor)
        self.generate(self.doctor)
        booked = AppointmentSlot.objects.filter(doctor=self.doctor).first()
        booked.status = "booked"
        booked.save()
        response = self.client.post(f"/api/doctors/{self.doctor.id}/leaves/", {
            "start_date": str(self.monday), "end_date": str(self.monday)}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["blocked_slots"], 4)
        self.assertEqual([c["id"] for c in response.data["clashing_slots"]], [booked.id])
        self.assertEqual(AppointmentSlot.objects.filter(status="blocked").count(), 4)

    def test_doctor_manages_only_own_schedule(self):
        self.client.force_authenticate(self.doctor.user)
        self.assertEqual(self.add_schedule(self.doctor).status_code, 201)
        self.assertEqual(self.add_schedule(self.other).status_code, 403)

    def test_cannot_block_a_booked_slot(self):
        self.client.force_authenticate(self.admin)
        slot = AppointmentSlot.objects.create(doctor=self.doctor, slot_date=self.monday,
                                              start_time=time(9), end_time=time(9, 30), status="booked")
        self.assertEqual(self.client.patch(f"/api/slots/{slot.id}/block/").status_code, 409)

    def test_any_logged_in_user_can_list_free_slots(self):
        AppointmentSlot.objects.create(doctor=self.doctor, slot_date=self.monday,
                                       start_time=time(9), end_time=time(9, 30))
        self.client.force_authenticate(self.other.user)
        response = self.client.get(f"/api/slots/?doctor={self.doctor.id}&status=available")
        self.assertEqual(response.data["count"], 1)
        
class AppointmentTests(APITestCase):
    def setUp(self):
        call_command("seed_roles", verbosity=0)
        self.reception = self.make_user("r@example.com", "1000000001", "receptionist")
        self.nurse = self.make_user("n@example.com", "1000000002", "nurse")
        self.dept = Department.objects.create(name="General")
        self.doctor = self.make_doctor(1)
        self.patient = patient_services.create_patient(
            title="Mr", first_name="Ravi", last_name="Kumar", gender="male",
            date_of_birth=date(1990, 1, 1), marital_status="single", phone="9876543210",
            address="x", pin_code="682001", state="Kerala", city="Kochi", locality="Edappally")
        self.tomorrow = timezone.localdate() + timedelta(days=1)
        self.slot = AppointmentSlot.objects.create(
            doctor=self.doctor, slot_date=self.tomorrow, start_time=time(10), end_time=time(10, 30))

    def make_user(self, email, phone, role):
        user = User.objects.create_user(email=email, phone=phone, full_name=role, password="StrongPass123")
        assign_role(user, role)
        return user

    def make_doctor(self, n):
        return doctor_services.create_doctor(
            {"email": f"doc{n}@example.com", "phone": f"200000000{n}", "full_name": f"Doc {n}"},
            "StrongPass123", department=self.dept, registration_number=f"REG{n}",
            consultation_fee=500, slot_minutes=30)

    def book(self, slot=None):
        return self.client.post("/api/appointments/", {
            "patient": self.patient.id, "slot": (slot or self.slot).id, "reason": "fever"}, format="json")

    def test_booking_marks_slot_booked(self):
        self.client.force_authenticate(self.reception)
        response = self.book()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "booked")
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, "booked")

    def test_double_booking_returns_409(self):
        self.client.force_authenticate(self.reception)
        self.assertEqual(self.book().status_code, 201)
        self.assertEqual(self.book().status_code, 409)

    def test_database_blocks_two_active_appointments_on_one_slot(self):
        self.client.force_authenticate(self.reception)
        self.book()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Appointment.objects.create(
                patient=self.patient, doctor=self.doctor, slot=self.slot,
                appointment_date=self.tomorrow, source="phone", status="booked")

    def test_cancel_frees_slot_and_allows_rebooking(self):
        self.client.force_authenticate(self.reception)
        appointment_id = self.book().data["id"]
        response = self.client.post(f"/api/appointments/{appointment_id}/cancel/", {"reason": "busy"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, "available")
        self.assertEqual(self.book().status_code, 201)

    def test_cancel_during_leave_blocks_the_slot(self):
        self.client.force_authenticate(self.reception)
        appointment_id = self.book().data["id"]
        doctor_services.add_leave(self.doctor, self.tomorrow, self.tomorrow)
        self.client.post(f"/api/appointments/{appointment_id}/cancel/", {}, format="json")
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.status, "blocked")

    def test_walk_in_tokens_increase(self):
        self.client.force_authenticate(self.reception)
        body = {"patient": self.patient.id, "doctor": self.doctor.id}
        first = self.client.post("/api/appointments/walk-in/", body, format="json")
        second = self.client.post("/api/appointments/walk-in/", body, format="json")
        self.assertEqual((first.data["token_number"], second.data["token_number"]), (1, 2))
        self.assertEqual(first.data["status"], "checked_in")

    def test_status_flow(self):
        appointment = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, appointment_date=timezone.localdate(),
            source="phone", status="booked")
        url = f"/api/appointments/{appointment.id}"
        self.client.force_authenticate(self.reception)
        self.assertEqual(self.client.post(f"{url}/confirm/").data["status"], "confirmed")
        self.assertEqual(self.client.post(f"{url}/check-in/").data["status"], "checked_in")
        self.assertEqual(self.client.post(f"{url}/check-in/").status_code, 409)
        self.client.force_authenticate(self.doctor.user)
        self.assertEqual(self.client.post(f"{url}/start/").data["status"], "in_consultation")
        Consultation.objects.create(appointment=appointment, doctor=self.doctor, symptoms="Fever", diagnosis="Viral")
        self.assertEqual(self.client.post(f"{url}/complete/").data["status"], "completed")

    def test_doctor_sees_only_own_appointments(self):
        other = self.make_doctor(2)
        for doctor in (self.doctor, other):
            Appointment.objects.create(patient=self.patient, doctor=doctor,
                                       appointment_date=self.tomorrow, source="phone")
        self.client.force_authenticate(self.doctor.user)
        self.assertEqual(self.client.get("/api/appointments/").data["count"], 1)

    def test_nurse_cannot_book(self):
        self.client.force_authenticate(self.nurse)
        self.assertEqual(self.book().status_code, 403)