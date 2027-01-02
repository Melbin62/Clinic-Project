from rest_framework.permissions import BasePermission

from . import services


class IsPatient(BasePermission):
    message = "Your account is not linked to a patient record. Please contact reception."

    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated or not user.groups.filter(name="patient").exists():
            return False
        request.patient = services.patient_for_user(user)
        return request.patient is not None