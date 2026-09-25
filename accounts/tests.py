from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class EmailLoginTests(TestCase):
    def test_create_user_with_email_only(self):
        user = User.objects.create_user(email="admin@email.com", password="Senha@123")

        self.assertEqual(user.email, "admin@email.com")
        self.assertTrue(user.check_password("Senha@123"))

    def test_login_works_with_email(self):
        user = User.objects.create_user(email="usuario@email.com", password="Senha@123")

        response = self.client.post(
            reverse("accounts:login"),
            {"username": "usuario@email.com", "password": "Senha@123"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertEqual(response.wsgi_request.user.email, user.email)

    def test_public_registration_is_disabled(self):
        response = self.client.get("/register/")
        self.assertEqual(response.status_code, 404)

    def test_admin_can_update_user(self):
        admin = User.objects.create_user(
            email="admin@local.test",
            password="Senha@123",
            role=User.Role.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        user = User.objects.create_user(email="user@local.test", password="Senha@123")

        self.client.force_login(admin)
        response = self.client.post(
            reverse("accounts:admin_users_edit", args=[user.pk]),
            {"email": "user_novo@local.test", "role": User.Role.ADMIN},
            follow=True,
        )

        user.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(user.email, "user_novo@local.test")
        self.assertEqual(user.role, User.Role.ADMIN)

    def test_admin_can_delete_user(self):
        admin = User.objects.create_user(
            email="admin_delete@local.test",
            password="Senha@123",
            role=User.Role.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        user = User.objects.create_user(email="delete@local.test", password="Senha@123")

        self.client.force_login(admin)
        response = self.client.post(
            reverse("accounts:admin_users_delete", args=[user.pk]),
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
