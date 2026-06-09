from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg


class Kategoria(models.Model):
    nazwa = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["nazwa"]
        verbose_name = "kategoria"
        verbose_name_plural = "kategorie"

    def __str__(self):
        return self.nazwa


class Film(models.Model):
    tytul = models.CharField(max_length=200)
    opis = models.TextField()
    rok_produkcji = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1888), MaxValueValidator(2100)]
    )
    gatunek = models.CharField(max_length=100)
    czas_trwania = models.PositiveSmallIntegerField(
        help_text="Czas trwania w minutach."
    )
    plakat = models.ImageField(upload_to="posters/", blank=True)
    data_dodania = models.DateTimeField(auto_now_add=True)
    kategorie = models.ManyToManyField(
        Kategoria, related_name="filmy", blank=True
    )

    class Meta:
        ordering = ["-data_dodania", "tytul"]
        verbose_name = "film"
        verbose_name_plural = "filmy"

    def __str__(self):
        return self.tytul

    @property
    def srednia_ocen(self):
        return self.oceny.aggregate(srednia=Avg("wartosc"))["srednia"]

    @property
    def liczba_ocen(self):
        return self.oceny.count()


class Ulubiony(models.Model):
    uzytkownik = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ulubione",
    )
    film = models.ForeignKey(
        Film, on_delete=models.CASCADE, related_name="ulubiony_przez"
    )
    data_dodania = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["uzytkownik", "film"], name="unikalny_ulubiony"
            )
        ]
        ordering = ["-data_dodania"]
        verbose_name = "ulubiony film"
        verbose_name_plural = "ulubione filmy"

    def __str__(self):
        return f"{self.uzytkownik} - {self.film}"


class Ocena(models.Model):
    uzytkownik = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="oceny",
    )
    film = models.ForeignKey(
        Film, on_delete=models.CASCADE, related_name="oceny"
    )
    wartosc = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    data_dodania = models.DateTimeField(auto_now_add=True)
    data_aktualizacji = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["uzytkownik", "film"], name="unikalna_ocena"
            )
        ]
        verbose_name = "ocena"
        verbose_name_plural = "oceny"

    def __str__(self):
        return f"{self.film}: {self.wartosc}/10"


class Komentarz(models.Model):
    uzytkownik = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="komentarze",
    )
    film = models.ForeignKey(
        Film, on_delete=models.CASCADE, related_name="komentarze"
    )
    tresc = models.TextField(max_length=1000)
    data_dodania = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_dodania"]
        verbose_name = "komentarz"
        verbose_name_plural = "komentarze"

    def __str__(self):
        return f"{self.uzytkownik}: {self.tresc[:40]}"


class HistoriaOgladania(models.Model):
    uzytkownik = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="historia_ogladania",
    )
    film = models.ForeignKey(
        Film, on_delete=models.CASCADE, related_name="obejrzenia"
    )
    ostatnio_ogladany = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["uzytkownik", "film"], name="unikalna_historia"
            )
        ]
        ordering = ["-ostatnio_ogladany"]
        verbose_name = "wpis historii"
        verbose_name_plural = "historia oglądania"

    def __str__(self):
        return f"{self.uzytkownik} - {self.film}"
