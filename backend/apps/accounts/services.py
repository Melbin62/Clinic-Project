from django.contrib.auth.models import Group
from django.db import transaction

from .roles import ROLES

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission


@transaction.atomic
def assign_role(user, role_name):
    """Give the user exactly one role (Django Group)."""
    if role_name not in ROLES:
        raise ValueError(f"Unknown role: {role_name}")
    group = Group.objects.get(name=role_name)
    user.groups.set([group])
    return user



User = get_user_model()


@transaction.atomic
def create_staff(email, phone, full_name, password, role):
    user = User.objects.create_user(
        email=email, phone=phone, full_name=full_name, password=password
    )
    assign_role(user, role)
    return user


@transaction.atomic
def set_role_permissions(group, codenames):
    """codenames: list of 'app_label.codename'. Raises ValueError for unknown ones."""
    perms = []
    for item in codenames:
        app_label, codename = item.split(".")
        perm = Permission.objects.filter(
            content_type__app_label=app_label, codename=codename
        ).first()
        if not perm:
            raise ValueError(f"Unknown permission: {item}")
        perms.append(perm)
    group.permissions.set(perms)
    return group