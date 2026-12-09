from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth.hashers import check_password
from django.test import TestCase
from django.urls import reverse

from .models import Utilizator


class ShowroomTests(TestCase):
    def test_home_and_local_dates(self):
        target = reverse("magazin_audi:index")
        self.assertRedirects(self.client.get("/"), target)
        self.assertContains(self.client.get(target), "Descoperă")
        for value in ("zi", "timp", ""):
            response = self.client.get(reverse("magazin_audi:info"), {"data": value})
            self.assertTrue(response.context["moment"])

    def test_contact_handles_missing_and_invalid_cnp(self):
        url = reverse("magazin_audi:contact")
        data = {"nume": "Popescu", "data_nastere": "1994-04-15",
                "email": "demo@example.org", "confirmare_email": "demo@example.org",
                "tip_mesaj": "cerere", "subiect": "Detalii model", "zile_asteptare": 5,
                "mesaj": "Doresc detalii despre acest model Popescu"}
        self.assertTrue(self.client.post(url, {}).context["form"].errors)
        for value in ("1", "1ABCDEFGHIJKL", "1990231000000"):
            self.assertIn("CNP", self.client.post(url, {**data, "CNP": value}).context["form"].errors)
        with TemporaryDirectory() as folder, self.settings(BASE_DIR=Path(folder)):
            (Path(folder) / "magazin_audi").mkdir()
            self.assertRedirects(self.client.post(url, data), url)
            self.assertEqual(len(list(Path(folder).rglob("*.json"))), 1)

    def test_account_round_trip(self):
        register = reverse("magazin_audi:inregistrare")
        login = reverse("magazin_audi:login")
        profile = reverse("magazin_audi:utilizator")
        password = "test-only-password"
        data = {"username": "demo", "nume": "Demo", "email": "demo@example.org",
                "parola": password, "telefon": "0712345678", "judet": "Cluj",
                "oras": "Cluj", "strada": "Exemplu", "sex": "N"}
        self.assertRedirects(self.client.post(register, data), login)
        self.assertTrue(check_password(password, Utilizator.objects.get().parola))
        self.assertRedirects(self.client.post(login, {"username": "demo", "password": password}), profile)
        self.assertContains(self.client.get(profile), "demo@example.org")
        new_password = "another-test-password"
        change = self.client.post(reverse("magazin_audi:schimbare_parola"), {
            "parola_veche": password, "parola_noua1": new_password, "parola_noua2": new_password})
        self.assertRedirects(change, profile)
        self.assertTrue(check_password(new_password, Utilizator.objects.get().parola))
        self.assertRedirects(self.client.post(reverse("magazin_audi:logout")), login)
        self.assertEqual(self.client.get(profile).status_code, 302)

    def test_invalid_page_size_shows_form_error(self):
        for value in ("0", "0.5", "-1"):
            response = self.client.get(reverse("magazin_audi:produse"), {"nr_elem_pag": value})
            self.assertIn("nr_elem_pag", response.context["form"].errors)
