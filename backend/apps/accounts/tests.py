from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from rest_framework.test import APITestCase

from apps.accounts.services import assign_role

User = get_user_model()


class PermissionTests(APITestCase):
    def setUp(self):
        call_command("seed_roles")
        self.admin = self.make_user("a@example.com", "1111111111", "admin")
        self.nurse = self.make_user("n@example.com", "2222222222", "nurse")

    def make_user(self, email, phone, role):
        user = User.objects.create_user(
            email=email, phone=phone, full_name=role, password="StrongPass123"
        )
        assign_role(user, role)
        return user

    def test_anonymous_gets_401(self):
        self.assertEqual(self.client.get("/api/users/").status_code, 401)

    def test_role_without_permission_gets_403(self):
        self.client.force_authenticate(self.nurse)
        self.assertEqual(self.client.get("/api/users/").status_code, 403)

    def test_admin_gets_paginated_list(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("results", response.data)

    def test_admin_cannot_edit_own_role(self):
        self.client.force_authenticate(self.admin)
        group = Group.objects.get(name="admin")
        response = self.client.patch(
            f"/api/roles/{group.pk}/", {"permissions": []}, format="json"
        )
        self.assertEqual(response.status_code, 403)

    def test_validation_error_format(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post("/api/users/", {"email": "bad"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.data)
        self.assertIn("errors", response.data)