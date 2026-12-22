from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role

User = get_user_model()

PATIENT = {
    "title": "Mr", "first_name": "Ravi", "last_name": "Kumar", "gender": "male",
    "marital_status": "single", "phone": "9876543210", "address": "Street 1",
    "pin_code": "682001", "state": "Kerala", "city": "Kochi", "locality": "Edappally",
    "national_id_type": "aadhaar", "national_id_number": "123456781234", "consent": True,
}


class PatientTests(APITestCase):
    def setUp(self):
        call_command("seed_roles")
        self.reception = self.make("r@example.com", "1111111111", "receptionist")
        self.nurse = self.make("n@example.com", "2222222222", "nurse")

    def make(self, email, phone, role):
        user = User.objects.create_user(email=email, phone=phone, full_name=role, password="StrongPass123")
        assign_role(user, role)
        return user

    def test_reception_registers_patient_with_age(self):
        self.client.force_authenticate(self.reception)
        response = self.client.post("/api/patients/", {**PATIENT, "age_years": 30}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["patient_code"], f"P{response.data['id']:06d}")
        self.assertEqual(response.data["age"], 30)
        self.assertTrue(response.data["dob_is_estimated"])
        self.assertEqual(response.data["national_id_last4"], "1234")
        self.assertNotIn("national_id_number", response.data)

    def test_consent_is_required(self):
        self.client.force_authenticate(self.reception)
        body = {**PATIENT, "age_years": 30, "consent": False}
        self.assertEqual(self.client.post("/api/patients/", body, format="json").status_code, 400)

    def test_search_by_phone(self):
        self.client.force_authenticate(self.reception)
        self.client.post("/api/patients/", {**PATIENT, "age_years": 30}, format="json")
        response = self.client.get("/api/patients/?search=9876543210")
        self.assertEqual(response.data["count"], 1)

    def test_nurse_can_view_but_not_register(self):
        self.client.force_authenticate(self.nurse)
        self.assertEqual(self.client.get("/api/patients/").status_code, 200)
        response = self.client.post("/api/patients/", {**PATIENT, "age_years": 30}, format="json")
        self.assertEqual(response.status_code, 403)