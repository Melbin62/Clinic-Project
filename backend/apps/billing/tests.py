from django.test import TestCase

# Create your tests here.
from datetime import date

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role
from apps.appointments.models import Appointment
from apps.doctors import services as doctor_services
from apps.doctors.models import Department
from apps.patients import services as patient_services

User = get_user_model()


class BillingTests(APITestCase):
    def setUp(self):
        call_command("seed_roles", verbosity=0)
        self.cashier = self.make("b@example.com", "5000000001", "billing")
        self.admin = self.make("a@example.com", "5000000002", "admin")
        doctor = doctor_services.create_doctor(
            {"email": "d@example.com", "phone": "5000000003", "full_name": "Doc"}, "StrongPass123",
            department=Department.objects.create(name="General"),
            registration_number="R1", consultation_fee=500)
        patient = patient_services.create_patient(
            title="Mr", first_name="Ravi", last_name="Kumar", gender="male",
            date_of_birth=date(1990, 1, 1), marital_status="single", phone="9876543210",
            address="x", pin_code="682001", state="Kerala", city="Kochi", locality="Edappally")
        self.appointment = Appointment.objects.create(
            patient=patient, doctor=doctor, appointment_date=timezone.localdate(),
            source="phone", status="completed")
        self.client.force_authenticate(self.cashier)

    def make(self, email, phone, role):
        user = User.objects.create_user(email=email, phone=phone, full_name=role, password="StrongPass123")
        assign_role(user, role)
        return user

    def create(self):
        return self.client.post("/api/bills/", {
            "appointment": self.appointment.id,
            "items": [{"item_type": "test", "description": "Blood test", "quantity": 1, "unit_price": "200"}],
        }, format="json")

    def pay(self, bill_id, amount):
        return self.client.post(f"/api/bills/{bill_id}/payments/",
                                {"amount": amount, "method": "cash"}, format="json")

    def test_bill_includes_consultation_fee(self):
        response = self.create()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["total"], "700.00")

    def test_only_one_clinic_bill(self):
        self.create()
        self.assertEqual(self.create().status_code, 409)

    def test_part_payment_then_full(self):
        bill_id = self.create().data["id"]
        self.assertEqual(self.pay(bill_id, "300").data["status"], "partially_paid")
        self.assertEqual(self.pay(bill_id, "500").status_code, 400)
        self.assertEqual(self.pay(bill_id, "400").data["status"], "paid")

    def test_paid_bill_cannot_be_cancelled(self):
        bill_id = self.create().data["id"]
        self.pay(bill_id, "700")
        self.assertEqual(self.client.post(f"/api/bills/{bill_id}/cancel/").status_code, 409)

    def test_refund_needs_approval_permission(self):
        payment = self.pay(self.create().data["id"], "700").data["payments"][0]["id"]
        url = f"/api/payments/{payment}/refund/"
        body = {"amount": "100", "reason": "Test not done"}
        self.assertEqual(self.client.post(url, body, format="json").status_code, 403)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post(url, body, format="json").data["status"], "partially_refunded")
        self.assertEqual(self.client.post(url, {**body, "amount": "700"}, format="json").status_code, 400)

    def test_daily_summary(self):
        self.pay(self.create().data["id"], "700")
        self.assertEqual(self.client.get("/api/billing/daily-summary/").data["net_total"], "700.00")

    def test_receipt_is_a_pdf(self):
        bill_id = self.create().data["id"]
        self.pay(bill_id, "700")
        response = self.client.get(f"/api/bills/{bill_id}/receipt/")
        self.assertTrue(response.content.startswith(b"%PDF"))