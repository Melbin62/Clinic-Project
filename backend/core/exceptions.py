from rest_framework.exceptions import APIException, ValidationError
from rest_framework.views import exception_handler


class Conflict(APIException):
    """Use for double booking: raise Conflict("Slot already taken.")"""
    status_code = 409
    default_detail = "Conflict."
    default_code = "conflict"


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    if isinstance(exc, ValidationError):
        response.data = {"detail": "Validation failed.", "errors": response.data}
    return response