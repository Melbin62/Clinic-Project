from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from apps.accounts.roles import ROLES, ROLE_PERMISSIONS


class Command(BaseCommand):
    help = "Create the 7 role groups and assign permissions (safe to re-run)."

    def handle(self, *args, **options):
        for role in ROLES:
            group, created = Group.objects.get_or_create(name=role)
            found, missing = [], []

            for item in ROLE_PERMISSIONS.get(role, []):
                app_label, codename = item.split(".")
                perm = Permission.objects.filter(
                    content_type__app_label=app_label, codename=codename
                ).first()
                (found if perm else missing).append(perm or item)

            group.permissions.set(found)
            self.stdout.write(
                f"{'Created' if created else 'Updated'} {role}: "
                f"{len(found)} permissions, {len(missing)} not available yet"
            )