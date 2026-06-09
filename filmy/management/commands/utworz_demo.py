from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from filmy.models import Film, Kategoria


FILMY = [
    {
        "tytul": "Granica ciszy",
        "opis": (
            "Doświadczona reporterka wraca do rodzinnego miasta, gdzie zaginięcie "
            "młodego naukowca odsłania sieć tajemnic sięgających wiele lat wstecz."
        ),
        "rok_produkcji": 2025,
        "gatunek": "Thriller",
        "czas_trwania": 118,
        "kategorie": ["Thriller", "Dramat"],
    },
    {
        "tytul": "Orbita 9",
        "opis": (
            "Załoga stacji badawczej odbiera sygnał, który może zmienić wiedzę "
            "ludzkości o kosmosie. Odpowiedź niesie jednak nieoczekiwane ryzyko."
        ),
        "rok_produkcji": 2024,
        "gatunek": "Science fiction",
        "czas_trwania": 132,
        "kategorie": ["Science fiction", "Przygodowy"],
    },
    {
        "tytul": "Ostatni kadr",
        "opis": (
            "Starzejący się fotograf wyrusza w podróż przez Europę, aby odnaleźć "
            "osobę widoczną na najważniejszym zdjęciu jego kariery."
        ),
        "rok_produkcji": 2023,
        "gatunek": "Dramat",
        "czas_trwania": 104,
        "kategorie": ["Dramat"],
    },
    {
        "tytul": "Kod Feniksa",
        "opis": (
            "Programistka odkrywa, że opracowany przez nią algorytm jest używany "
            "do przewidywania przestępstw, których jeszcze nie popełniono."
        ),
        "rok_produkcji": 2025,
        "gatunek": "Kryminał",
        "czas_trwania": 126,
        "kategorie": ["Kryminał", "Thriller"],
    },
    {
        "tytul": "Lato na końcu świata",
        "opis": (
            "Grupa przyjaciół spotyka się po latach w nadmorskim pensjonacie. "
            "Jeden weekend wystarczy, by ich dawne plany zderzyły się z dorosłością."
        ),
        "rok_produkcji": 2024,
        "gatunek": "Komedia",
        "czas_trwania": 98,
        "kategorie": ["Komedia", "Obyczajowy"],
    },
    {
        "tytul": "Po drugiej stronie snu",
        "opis": (
            "Młoda neurolog testuje urządzenie pozwalające dzielić sny. Wkrótce "
            "uczestnicy eksperymentu przestają rozpoznawać własne wspomnienia."
        ),
        "rok_produkcji": 2022,
        "gatunek": "Science fiction",
        "czas_trwania": 111,
        "kategorie": ["Science fiction", "Thriller"],
    },
]


class Command(BaseCommand):
    help = "Tworzy przykładowe filmy, kategorie i konto administratora."

    def handle(self, *args, **options):
        for dane in FILMY:
            nazwy_kategorii = dane["kategorie"]
            film, _ = Film.objects.update_or_create(
                tytul=dane["tytul"],
                defaults={
                    klucz: wartosc
                    for klucz, wartosc in dane.items()
                    if klucz != "kategorie"
                },
            )
            film.kategorie.set(
                [
                    Kategoria.objects.get_or_create(nazwa=nazwa)[0]
                    for nazwa in nazwy_kategorii
                ]
            )

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@example.com",
                password="admin12345",
            )
            self.stdout.write(
                self.style.WARNING(
                    "Utworzono konto admin / admin12345. Zmień hasło po zalogowaniu."
                )
            )

        self.stdout.write(self.style.SUCCESS("Dane demonstracyjne są gotowe."))
