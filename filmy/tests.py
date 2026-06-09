from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Film, HistoriaOgladania, Komentarz, Ocena, Ulubiony


class AplikacjaFilmowaTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="anna", password="TestoweHaslo123!"
        )
        self.inny_user = User.objects.create_user(
            username="jan", password="TestoweHaslo123!"
        )
        self.film = Film.objects.create(
            tytul="Kosmiczna podróż",
            opis="Opis filmu testowego.",
            rok_produkcji=2024,
            gatunek="Science fiction",
            czas_trwania=120,
        )

    def test_strona_glowna_i_wyszukiwanie_sa_publiczne(self):
        odpowiedz = self.client.get(reverse("home"), {"q": "science"})

        self.assertEqual(odpowiedz.status_code, 200)
        self.assertContains(odpowiedz, self.film.tytul)

    def test_wyszukiwanie_po_tytule(self):
        odpowiedz = self.client.get(reverse("home"), {"q": "Kosmiczna"})

        self.assertContains(odpowiedz, self.film.tytul)

    def test_rejestracja_loguje_uzytkownika(self):
        odpowiedz = self.client.post(
            reverse("rejestracja"),
            {
                "username": "nowy",
                "email": "nowy@example.com",
                "password1": "MocneHasloTestowe123!",
                "password2": "MocneHasloTestowe123!",
            },
        )

        self.assertRedirects(odpowiedz, reverse("home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), User.objects.get(username="nowy").pk)

    def test_wejscie_w_szczegoly_zapisuje_jeden_wpis_historii(self):
        self.client.force_login(self.user)
        url = reverse("szczegoly_filmu", args=[self.film.pk])

        self.client.get(url)
        self.client.get(url)

        self.assertEqual(
            HistoriaOgladania.objects.filter(
                uzytkownik=self.user, film=self.film
            ).count(),
            1,
        )

    def test_ulubione_mozna_dodac_i_usunac(self):
        self.client.force_login(self.user)
        url = reverse("przelacz_ulubiony", args=[self.film.pk])

        self.client.post(url)
        self.assertTrue(
            Ulubiony.objects.filter(
                uzytkownik=self.user, film=self.film
            ).exists()
        )

        self.client.post(url)
        self.assertFalse(
            Ulubiony.objects.filter(
                uzytkownik=self.user, film=self.film
            ).exists()
        )

    def test_ocena_jest_aktualizowana_zamiast_duplikowana(self):
        self.client.force_login(self.user)
        url = reverse("ocen_film", args=[self.film.pk])

        self.client.post(url, {"wartosc": 7})
        self.client.post(url, {"wartosc": 9})

        oceny = Ocena.objects.filter(uzytkownik=self.user, film=self.film)
        self.assertEqual(oceny.count(), 1)
        self.assertEqual(oceny.get().wartosc, 9)
        self.assertEqual(self.film.srednia_ocen, 9)

    def test_uzytkownik_moze_usunac_wlasny_komentarz(self):
        komentarz = Komentarz.objects.create(
            uzytkownik=self.user, film=self.film, tresc="Dobry film."
        )
        self.client.force_login(self.user)

        self.client.post(reverse("usun_komentarz", args=[komentarz.pk]))

        self.assertFalse(Komentarz.objects.filter(pk=komentarz.pk).exists())

    def test_uzytkownik_nie_moze_usunac_cudzego_komentarza(self):
        komentarz = Komentarz.objects.create(
            uzytkownik=self.inny_user,
            film=self.film,
            tresc="Cudzy komentarz.",
        )
        self.client.force_login(self.user)

        odpowiedz = self.client.post(
            reverse("usun_komentarz", args=[komentarz.pk])
        )

        self.assertEqual(odpowiedz.status_code, 404)
        self.assertTrue(Komentarz.objects.filter(pk=komentarz.pk).exists())

    def test_operacje_zapisu_wymagaja_logowania(self):
        odpowiedz = self.client.post(
            reverse("przelacz_ulubiony", args=[self.film.pk])
        )

        self.assertEqual(odpowiedz.status_code, 302)
        self.assertIn(reverse("login"), odpowiedz.url)
