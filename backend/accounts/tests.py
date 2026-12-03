from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class ProfileViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="ana", password="pass1234", email="ana@example.com")
        User.objects.create_user(username="luis", password="pass1234", email="luis@example.com")
        cls.url = reverse("accounts:profile")

    def test_requires_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_shows_profile(self):
        self.client.login(username="ana", password="pass1234")
        response = self.client.get(self.url)
        self.assertContains(response, "@ana")
        self.assertContains(response, "Editar perfil")

    def test_updates_profile(self):
        self.client.login(username="ana", password="pass1234")
        response = self.client.post(self.url, {
            "first_name": "Ana", "last_name": "López",
            "email": "nueva@example.com", "bio": "Me gusta leer",
        })
        self.assertRedirects(response, self.url)
        self.user.refresh_from_db()
        self.assertEqual(self.user.get_full_name(), "Ana López")
        self.assertEqual(self.user.email, "nueva@example.com")
        self.assertEqual(self.user.bio, "Me gusta leer")

    def test_rejects_email_of_other_user(self):
        self.client.login(username="ana", password="pass1234")
        response = self.client.post(self.url, {"email": "LUIS@example.com"})
        self.assertContains(response, "Ya existe otra cuenta con este correo.")
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "ana@example.com")
