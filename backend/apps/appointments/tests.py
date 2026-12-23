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

from .models import AppointmentSlot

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