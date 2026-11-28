import re

from django.core import mail
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import CustomUser, EmailCode


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class AccountTests(APITestCase):
    email = "student@example.com"
    password = "1"
    new_password = "2"

    def register(self, **overrides):
        return self.client.post("/reg/", {
            "username": "student", "email": self.email, "password": self.password,
            "password2": self.password, **overrides,
        }, format="json")

    def code(self):
        return re.search(r"\b[0-9]{6}\b", mail.outbox[-1].body).group()

    def login(self, password=None):
        return self.client.post("/login/", {
            "username": "student", "password": password or self.password,
        })

    def test_register_confirm_and_login(self):
        response = self.register(balance=5000)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["balance"], 100)
        self.assertEqual(self.login().status_code, 401)
        self.assertEqual(self.register(username="another", email=self.email.upper()).status_code, 400)

        code = self.code()
        self.assertEqual(self.client.post("/confirm-email/", {"email": self.email, "code": code}).status_code, 200)
        self.assertEqual(self.client.post("/confirm-email/", {"email": self.email, "code": code}).status_code, 400)
        self.assertEqual(self.login().data["balance"], 100)
        CustomUser.objects.filter(email=self.email).update(balance=60)
        self.assertEqual(self.login().data["balance"], 60)

    def test_email_code_can_be_resent_and_used_after_wrong_guesses(self):
        self.register()
        for _ in range(6):
            response = self.client.post("/confirm-email/", {"email": self.email, "code": "000000"})
            self.assertEqual(response.status_code, 400)

        self.assertEqual(self.client.post("/resend-code/", {"email": self.email}).status_code, 200)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(EmailCode.objects.get().code, self.code())
        self.assertEqual(self.client.post("/confirm-email/", {"email": self.email, "code": self.code()}).status_code, 200)

    def test_password_reset_and_change_invalidate_old_tokens(self):
        CustomUser.objects.create_user("student", email=self.email, password=self.password)
        tokens = self.login().data
        generic_reply = self.client.post("/forgot-password/", {"email": "unknown@example.com"})
        known_reply = self.client.post("/forgot-password/", {"email": self.email})
        self.assertEqual(generic_reply.data, known_reply.data)

        payload = {"email": self.email, "code": self.code(), "new_password": self.new_password}
        invalid = self.client.post("/reset-password/", {**payload, "new_password": ""})
        self.assertEqual(invalid.status_code, 400)
        self.assertIn("new_password", invalid.data)
        self.assertEqual(self.client.post("/reset-password/", payload).status_code, 200)
        self.assertEqual(self.client.post("/reset-password/", payload).status_code, 400)
        self.assertEqual(self.client.post("/refresh/", {"refresh": tokens["refresh"]}).status_code, 401)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        self.assertEqual(self.client.get("/profile/").status_code, 401)
        self.client.credentials()
        self.assertEqual(self.login().status_code, 401)
        tokens = self.login(self.new_password).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")

        change = {"old_password": self.new_password, "new_password": self.password}
        self.assertEqual(self.client.post("/change-password/", {**change, "old_password": "wrong"}).status_code, 400)
        self.assertEqual(self.client.post("/change-password/", change).status_code, 200)
        self.assertEqual(self.client.get("/profile/").status_code, 401)
        self.client.credentials()
        self.assertEqual(self.login().status_code, 200)

    def test_logout_blacklists_refresh(self):
        CustomUser.objects.create_user("student", email=self.email, password=self.password)
        tokens = self.login().data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        self.assertEqual(self.client.post("/logout/", {"refresh": tokens["refresh"]}).status_code, 200)
        self.client.credentials()
        self.assertEqual(self.client.post("/refresh/", {"refresh": tokens["refresh"]}).status_code, 401)
