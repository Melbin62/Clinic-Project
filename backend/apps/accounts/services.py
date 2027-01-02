from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db import transaction

from .roles import ROLES

User = get_user_model()


@transaction.atomic
def assign_role(user, role_name):
    """Give the user exactly one role (Django Group)."""
    if role_name not in ROLES:
        raise ValueError(f"Unknown role: {role_name}")
    group = Group.objects.get(name=role_name)
    user.groups.set([group])
    return user


@transaction.atomic
def create_staff(email, phone, full_name, password, role):
    user = User.objects.create_user(
        email=email, phone=phone, full_name=full_name, password=password)
    assign_role(user, role)
    return user


@transaction.atomic
def set_role_permissions(group, codenames):
    """codenames: list of 'app_label.codename'. Raises ValueError for unknown ones."""
    perms = []
    for item in codenames:
        app_label, codename = item.split(".")
        perm = Permission.objects.filter(
            content_type__app_label=app_label, codename=codename).first()
        if not perm:
            raise ValueError(f"Unknown permission: {item}")
        perms.append(perm)
    group.permissions.set(perms)
    return group


def find_conflicts(email=None, phone=None, exclude_id=None):
    """Return field errors if the email or phone is already used."""
    others = User.objects.exclude(pk=exclude_id)
    errors = {}
    if email and others.filter(email__iexact=email).exists():
        errors["email"] = ["A user with this email already exists."]
    if phone and others.filter(phone=phone).exists():
        errors["phone"] = ["A user with this phone already exists."]
    return errors


def update_profile(user, **fields):
    for key in ("email", "phone", "full_name"):
        if key in fields:
            setattr(user, key, fields[key])
    user.save()
    return user


def get_setting(key, default=None):
    from .models import ClinicSetting

    row = ClinicSetting.objects.filter(key=key).first()
    return row.value if row else default

def create_patient_user(email, phone, full_name, password):
    return create_staff(email, phone, full_name, password, "patient")


def find_patient_user(email):
    return User.objects.filter(email__iexact=email, groups__name="patient", is_active=True).first()