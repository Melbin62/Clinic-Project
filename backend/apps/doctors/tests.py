from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role

from .models import Department

User = get_user_model()


class DoctorTests(APITestCase):
    def setUp(self):
        call_command("seed_roles")
        self.admin = User.objects.create_user(email="a@example.com", phone="1111111111",
                                              full_name="Admin", password="StrongPass123")
        assign_role(self.admin, "admin")
        self.dept = Department.objects.create(name="Cardiology")

    def doctor_body(self, **extra):
        return {"full_name": "Asha Nair", "email": "asha@example.com", "phone": "9999999999",
                "password": "StrongPass123", "department": self.dept.id,
                "registration_number": "KMC123", "consultation_fee": "500.00", **extra}

    def test_admin_creates_doctor_with_login_and_role(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/doctors/", self.doctor_body(), format="json")
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(email="asha@example.com")
        self.assertEqual(user.groups.first().name, "doctor")

    def test_duplicate_email_is_rejected(self):
        self.client.force_authenticate(self.admin)
        self.client.post("/api/doctors/", self.doctor_body(), format="json")
        response = self.client.post(
            "/api/doctors/", self.doctor_body(phone="8888888888", registration_number="X2"), format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data["errors"])

    def test_doctor_cannot_create_doctor(self):
        doctor_user = User.objects.create_user(email="d@example.com", phone="2222222222",
                                               full_name="Dr D", password="StrongPass123")
        assign_role(doctor_user, "doctor")
        self.client.force_authenticate(doctor_user)
        response = self.client.post("/api/doctors/", self.doctor_body(), format="json")
        self.assertEqual(response.status_code, 403)