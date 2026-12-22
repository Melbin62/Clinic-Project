from django.conf import settings
from django.db import models


class Patient(models.Model):
    TITLES = [(t, t) for t in ["Mr", "Mrs", "Ms", "Master", "Dr", "Baby", "Baby of"]]
    GENDERS = [("male", "Male"), ("female", "Female"), ("other", "Other")]
    MARITAL = [("single", "Single"), ("married", "Married"), ("divorced", "Divorced"),
               ("widowed", "Widowed"), ("other", "Other")]
    ID_TYPES = [("aadhaar", "Aadhaar"), ("passport", "Passport"), ("voter_id", "Voter ID"),
                ("driving_license", "Driving licence"), ("other", "Other")]

    patient_code = models.CharField(max_length=20, unique=True, null=True, blank=True, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.PROTECT, related_name="patient")
    title = models.CharField(max_length=10, choices=TITLES)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    gender = models.CharField(max_length=10, choices=GENDERS)
    date_of_birth = models.DateField()
    dob_is_estimated = models.BooleanField(default=False)
    marital_status = models.CharField(max_length=10, choices=MARITAL)
    phone = models.CharField(max_length=15, db_index=True)
    email = models.EmailField(blank=True)
    address = models.TextField()
    pin_code = models.CharField(max_length=10)
    state = models.CharField(max_length=60)
    city = models.CharField(max_length=60)
    locality = models.CharField(max_length=80)
    national_id_type = models.CharField(max_length=20, choices=ID_TYPES, blank=True)
    national_id_last4 = models.CharField(max_length=4, blank=True)
    blood_group = models.CharField(max_length=5, blank=True)
    allergies = models.TextField(blank=True)
    chronic_conditions = models.TextField(blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    consent_accepted_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)  # soft delete
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.patient_code} {self.first_name} {self.last_name}"