from django.test import TestCase

# Create your tests here.
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role
from apps.appointments.models import Appointment
from apps.billing.models import Bill
from apps.clinical.models import Consultation, Prescription, PrescriptionItem
from apps.doctors import services as doctor_services
from apps.doctors.models import Department
from apps.patients import services as patient_services

from .models import Medicine, MedicineBatch, Purchase, PurchaseItem, Supplier

User = get_user_model()


class PharmacyTests(APITestCase):
    def setUp(self):
        call_command("seed_roles", verbosity=0)
        self.pharmacist = User.objects.create_user(
            email="p@example.com", phone="4000000001", full_name="Pharma", password="StrongPass123")
        assign_role(self.pharmacist, "pharmacy")
        self.doctor = doctor_services.create_doctor(
            {"email": "d@example.com", "phone": "4000000002", "full_name": "Doc"}, "StrongPass123",
            department=Department.objects.create(name="General"),
            registration_number="R1", consultation_fee=500)
        patient = patient_services.create_patient(
            title="Mr", first_name="Ravi", last_name="Kumar", gender="male",
            date_of_birth=date(1990, 1, 1), marital_status="single", phone="9876543210",
            address="x", pin_code="682001", state="Kerala", city="Kochi", locality="Edappally")
        appointment = Appointment.objects.create(
            patient=patient, doctor=self.doctor, appointment_date=timezone.localdate(),
            source="phone", status="completed")
        note = Consultation.objects.create(
            appointment=appointment, doctor=self.doctor, symptoms="x", diagnosis="x")
        self.prescription = Prescription.objects.create(consultation=note)
        self.medicine = Medicine.objects.create(name="Paracetamol", form="tablet", unit_price=2)
        self.item = PrescriptionItem.objects.create(
            prescription=self.prescription, medicine=self.medicine, dosage="1",
            frequency="1-0-1", duration_days=5, quantity=10)
        self.early, self.later, self.expired = [
            self.batch("EARLY", 30, 5), self.batch("LATER", 90, 20), self.batch("OLD", -1, 50)]
        self.client.force_authenticate(self.pharmacist)

    def batch(self, number, days, quantity):
        return MedicineBatch.objects.create(
            medicine=self.medicine, batch_number=number, quantity_in_stock=quantity,
            expiry_date=timezone.localdate() + timedelta(days=days), purchase_price=1)

    def dispense(self, quantity):
        return self.client.post(
            f"/api/pharmacy/prescriptions/{self.prescription.id}/dispense/",
            {"items": [{"item": self.item.id, "quantity": quantity}]}, format="json")

    def stock(self):
        return [MedicineBatch.objects.get(pk=b.pk).quantity_in_stock
                for b in (self.early, self.later, self.expired)]

    def test_uses_earliest_expiry_and_skips_expired(self):
        response = self.dispense(8)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.stock(), [0, 17, 50])
        self.assertEqual(response.data["total"], "16.00")

    def test_second_dispense_uses_same_bill(self):
        self.dispense(4)
        self.assertEqual(self.dispense(6).data["total"], "20.00")
        self.assertEqual(Bill.objects.count(), 1)
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.status, "dispensed")

    def test_not_enough_stock_changes_nothing(self):
        self.item.quantity = 100
        self.item.save()
        self.assertEqual(self.dispense(30).status_code, 409)
        self.assertEqual(self.stock(), [5, 20, 50])
        self.assertEqual(Bill.objects.count(), 0)

    def test_cannot_exceed_prescribed_quantity(self):
        self.assertEqual(self.dispense(11).status_code, 400)

    def test_purchase_is_received_only_once(self):
        purchase = Purchase.objects.create(
            supplier=Supplier.objects.create(name="ABC", phone="1"),
            invoice_number="I1", purchase_date=timezone.localdate())
        PurchaseItem.objects.create(
            purchase=purchase, medicine=self.medicine, batch_number="NEW",
            expiry_date=timezone.localdate() + timedelta(days=200), quantity=100, unit_cost=1)
        url = f"/api/purchases/{purchase.id}/receive/"
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 409)
        self.assertEqual(MedicineBatch.objects.get(batch_number="NEW").quantity_in_stock, 100)

    def test_adjustment_cannot_go_negative(self):
        response = self.client.post("/api/pharmacy/stock/adjust/", {
            "batch": self.early.id, "quantity": -6, "movement_type": "wastage"}, format="json")
        self.assertEqual(response.status_code, 409)

    def test_doctor_cannot_dispense(self):
        self.client.force_authenticate(self.doctor.user)
        self.assertEqual(self.dispense(1).status_code, 403)