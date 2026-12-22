from rest_framework.permissions import BasePermission
from rest_framework.permissions import SAFE_METHODS



class DjangoPermissionRequired(BasePermission):
    """Deny by default. A view must set `required_permission`:
    - a string:  "billing.record_payment"
    - a list:    ["a.x", "b.y"]  (all are needed)
    - a dict:    {"GET": "patients.view_patient", "POST": "patients.add_patient"}
    A method missing from the dict is refused.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        required = getattr(view, "required_permission", None)
        if isinstance(required, dict):
            required = required.get(request.method)
        if not required:
            return False

        perms = [required] if isinstance(required, str) else required
        return all(user.has_perm(p) for p in perms)
    
    


class ReadAuthenticatedWritePermission(DjangoPermissionRequired):
    """Any logged-in user can read. Writes need `required_permission`."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return super().has_permission(request, view)