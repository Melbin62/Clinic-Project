from django.contrib.auth.models import Group
from django.db import transaction

from .roles import ROLES


@transaction.atomic
def assign_role(user, role_name):
    """Give the user exactly one role (Django Group)."""
    if role_name not in ROLES:
        raise ValueError(f"Unknown role: {role_name}")
    group = Group.objects.get(name=role_name)
    user.groups.set([group])
    return user