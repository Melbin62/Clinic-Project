ROLES = ["admin", "doctor", "receptionist", "nurse", "pharmacy", "billing", "patient"]

# Format: "app_label.codename". Missing ones are skipped until their model exists.
ROLE_PERMISSIONS = {
    "admin": [
        "accounts.view_user", "accounts.add_user", "accounts.change_user",
        "accounts.view_auditlog", "accounts.manage_settings",
        "patients.view_patient",
        "appointments.confirm_appointment", "appointments.mark_no_show",
        "clinical.view_consultation",
        "pharmacy.manage_stock",
        "billing.approve_refund", "billing.cancel_bill",
        "reports.view_report",
        "auth.view_group", "auth.change_group",
        "patients.add_patient", "patients.change_patient",
        "doctors.add_department", "doctors.change_department",
        "doctors.add_doctor", "doctors.change_doctor",
        "doctors.view_doctorschedule", "doctors.add_doctorschedule",
        "doctors.change_doctorschedule", "doctors.delete_doctorschedule",
        "doctors.view_doctorleave", "doctors.add_doctorleave", "doctors.delete_doctorleave",
        "appointments.add_appointmentslot", "appointments.change_appointmentslot",
        "appointments.view_appointment", "appointments.add_appointment", "appointments.change_appointment",
    ],
    "doctor": [
        "patients.view_patient",
        "clinical.write_consultation", "clinical.write_prescription",
        "clinical.view_consultation",
        "doctors.view_doctorschedule", "doctors.add_doctorschedule",
        "doctors.change_doctorschedule", "doctors.delete_doctorschedule",
        "doctors.view_doctorleave", "doctors.add_doctorleave", "doctors.delete_doctorleave",
        "appointments.add_appointmentslot", "appointments.change_appointmentslot",
        "appointments.view_appointment", "appointments.start_consultation", "appointments.complete_appointment",
    ],
    "receptionist": [
        "patients.view_patient", "patients.add_patient", "patients.change_patient",
        "appointments.confirm_appointment", "appointments.checkin_appointment",
        "appointments.mark_no_show",
        "appointments.view_appointment", "appointments.add_appointment", "appointments.change_appointment",
    ],
    "nurse": [
        "patients.view_patient",
        "clinical.add_vitals", "clinical.change_vitals",
        "appointments.view_appointment",
    ],
    "pharmacy": [
        "pharmacy.dispense_prescription", "pharmacy.manage_stock",
    ],
    "billing": [
        "billing.record_payment", "billing.cancel_bill",
        "patients.view_patient",
        "appointments.view_appointment",
    ],
    "patient": [],  # patients get object-level access only ("own" records)
}