from django.test import TestCase

# Create your tests here.
import shutil
import tempfile
from datetime import date

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role
from apps.appointments.models import Appointment
from apps.doctors import services as doctor_services
from apps.doctors.models import Department
from apps.patients import services as patient_services
from apps.pharmacy.models import Medicine

User = get_user_model()
TEMP = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP)
class ClinicalTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        call_command("seed_roles", verbosity=0)
        dept = Department.objects.create(name="General")
        self.doctor, self.other = [doctor_services.create_doctor(
            {"email": f"d{n}@example.com", "phone": f"300000000{n}", "full_name": f"Doc {n}"},
            "StrongPass123", department=dept, registration_number=f"R{n}", consultation_fee=500)
            for n in (1, 2)]
        self.nurse = User.objects.create_user(email="n@example.com", phone="3000000009",
                                              full_name="Nurse", password="StrongPass123")
        assign_role(self.nurse, "nurse")
        self.patient = patient_services.create_patient(
            title="Mr", first_name="Ravi", last_name="Kumar", gender="male",
            date_of_birth=date(1990, 1, 1), marital_status="single", phone="9876543210",
            address="x", pin_code="682001", state="Kerala", city="Kochi", locality="Edappally")
        self.appointment = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor, appointment_date=timezone.localdate(),
            source="phone", status="checked_in")
        self.url = f"/api/appointments/{self.appointment.id}"

    def start(self):
        self.appointment.status = "in_consultation"
        self.appointment.save()
        self.client.force_authenticate(self.doctor.user)

    def write_note(self):
        return self.client.post(f"{self.url}/consultation/",
                                {"symptoms": "Fever", "diagnosis": "Viral"}, format="json")

    def test_nurse_records_vitals(self):
        self.client.force_authenticate(self.nurse)
        response = self.client.post(f"{self.url}/vitals/", {"pulse": 80}, format="json")
        self.assertEqual(response.status_code, 201)

    def test_no_vitals_before_check_in(self):
        self.appointment.status = "booked"
        self.appointment.save()
        self.client.force_authenticate(self.nurse)
        response = self.client.post(f"{self.url}/vitals/", {"pulse": 80}, format="json")
        self.assertEqual(response.status_code, 409)

    def test_other_doctor_cannot_write_notes(self):
        self.start()
        self.client.force_authenticate(self.other.user)
        self.assertEqual(self.write_note().status_code, 404)

    def test_complete_needs_notes(self):
        self.start()
        self.assertEqual(self.client.post(f"{self.url}/complete/").status_code, 409)
        self.assertEqual(self.write_note().status_code, 201)
        self.assertEqual(self.client.post(f"{self.url}/complete/").status_code, 200)

    def test_one_prescription_per_consultation(self):
        self.start()
        note_id = self.write_note().data["id"]
        medicine = Medicine.objects.create(name="Paracetamol", form="tablet", strength="500mg", unit_price=2)
        body = {"items": [{"medicine": medicine.id, "dosage": "1", "frequency": "1-0-1",
                           "duration_days": 3, "quantity": 6}]}
        url = f"/api/consultations/{note_id}/prescription/"
        self.assertEqual(self.client.post(url, body, format="json").status_code, 201)
        self.assertEqual(self.client.post(url, body, format="json").status_code, 409)

    def test_nurse_cannot_read_notes(self):
        self.client.force_authenticate(self.nurse)
        self.assertEqual(self.client.get(f"{self.url}/consultation/").status_code, 403)

    def test_upload_checks_file_content(self):
        self.client.force_authenticate(self.doctor.user)
        url = f"/api/patients/{self.patient.id}/documents/"
        for content, expected in [(b"not a pdf", 400), (b"%PDF-1.4 test", 201)]:
            body = {"document_type": "lab_report", "file": SimpleUploadedFile("a.pdf", content)}
            self.assertEqual(self.client.post(url, body, format="multipart").status_code, expected)