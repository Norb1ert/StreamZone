from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import KomentarzForm, OcenaForm, ProfilForm, RejestracjaForm
from .models import Film, HistoriaOgladania, Komentarz, Ocena, Ulubiony


def home(request):
    zapytanie = request.GET.get("q", "").strip()
    filmy = Film.objects.prefetch_related("kategorie").annotate(
        srednia=Avg("oceny__wartosc"),
        liczba_glosow=Count("oceny", distinct=True),
    )
    if zapytanie:
        filmy = filmy.filter(
            Q(tytul__icontains=zapytanie)
            | Q(gatunek__icontains=zapytanie)
        ).distinct()

    najnowsze = (
        Film.objects.prefetch_related("kategorie")
        .annotate(
            srednia=Avg("oceny__wartosc"),
            liczba_glosow=Count("oceny", distinct=True),
        )
        .order_by("-data_dodania")[:5]
    )
    return render(
        request,
        "filmy/home.html",
        {
            "filmy": filmy,
            "najnowsze": najnowsze,
            "zapytanie": zapytanie,
        },
    )


def szczegoly_filmu(request, pk):
    film = get_object_or_404(
        Film.objects.prefetch_related("kategorie", "komentarze__uzytkownik"),
        pk=pk,
    )
    czy_ulubiony = False
    ocena_uzytkownika = None

    if request.user.is_authenticated:
        historia, utworzono = HistoriaOgladania.objects.get_or_create(
            uzytkownik=request.user, film=film
        )
        if not utworzono:
            historia.ostatnio_ogladany = timezone.now()
            historia.save(update_fields=["ostatnio_ogladany"])
        czy_ulubiony = Ulubiony.objects.filter(
            uzytkownik=request.user, film=film
        ).exists()
        ocena_uzytkownika = Ocena.objects.filter(
            uzytkownik=request.user, film=film
        ).first()

    return render(
        request,
        "filmy/szczegoly.html",
        {
            "film": film,
            "czy_ulubiony": czy_ulubiony,
            "ocena_form": OcenaForm(instance=ocena_uzytkownika),
            "komentarz_form": KomentarzForm(),
        },
    )


def rejestracja(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = RejestracjaForm(request.POST)
        if form.is_valid():
            uzytkownik = form.save()
            login(request, uzytkownik)
            messages.success(request, "Konto zostało utworzone.")
            return redirect("home")
    else:
        form = RejestracjaForm()
    return render(request, "registration/rejestracja.html", {"form": form})


@login_required
def profil(request):
    if request.method == "POST":
        form = ProfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Dane profilu zostały zapisane.")
            return redirect("profil")
    else:
        form = ProfilForm(instance=request.user)
    return render(request, "filmy/profil.html", {"form": form})


@login_required
@require_POST
def przelacz_ulubiony(request, pk):
    film = get_object_or_404(Film, pk=pk)
    ulubiony, utworzono = Ulubiony.objects.get_or_create(
        uzytkownik=request.user, film=film
    )
    if utworzono:
        messages.success(request, f'Dodano „{film.tytul}” do ulubionych.')
    else:
        ulubiony.delete()
        messages.info(request, f'Usunięto „{film.tytul}” z ulubionych.')
    return redirect("szczegoly_filmu", pk=pk)


@login_required
def ulubione(request):
    wpisy = Ulubiony.objects.filter(
        uzytkownik=request.user
    ).select_related("film")
    return render(request, "filmy/ulubione.html", {"wpisy": wpisy})


@login_required
@require_POST
def ocen_film(request, pk):
    film = get_object_or_404(Film, pk=pk)
    ocena = Ocena.objects.filter(
        uzytkownik=request.user, film=film
    ).first()
    form = OcenaForm(request.POST, instance=ocena)
    if form.is_valid():
        nowa_ocena = form.save(commit=False)
        nowa_ocena.uzytkownik = request.user
        nowa_ocena.film = film
        nowa_ocena.save()
        messages.success(request, "Twoja ocena została zapisana.")
    else:
        messages.error(request, "Ocena musi być liczbą od 1 do 10.")
    return redirect("szczegoly_filmu", pk=pk)


@login_required
@require_POST
def dodaj_komentarz(request, pk):
    film = get_object_or_404(Film, pk=pk)
    form = KomentarzForm(request.POST)
    if form.is_valid():
        komentarz = form.save(commit=False)
        komentarz.uzytkownik = request.user
        komentarz.film = film
        komentarz.save()
        messages.success(request, "Komentarz został dodany.")
    else:
        messages.error(request, "Komentarz nie może być pusty.")
    return redirect("szczegoly_filmu", pk=pk)


@login_required
@require_POST
def usun_komentarz(request, pk):
    komentarz = get_object_or_404(
        Komentarz, pk=pk, uzytkownik=request.user
    )
    film_pk = komentarz.film_id
    komentarz.delete()
    messages.info(request, "Komentarz został usunięty.")
    return redirect("szczegoly_filmu", pk=film_pk)


@login_required
def historia(request):
    wpisy = HistoriaOgladania.objects.filter(
        uzytkownik=request.user
    ).select_related("film")
    return render(request, "filmy/historia.html", {"wpisy": wpisy})
