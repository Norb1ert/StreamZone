from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("rejestracja/", views.rejestracja, name="rejestracja"),
    path("profil/", views.profil, name="profil"),
    path("ulubione/", views.ulubione, name="ulubione"),
    path("historia/", views.historia, name="historia"),
    path("film/<int:pk>/", views.szczegoly_filmu, name="szczegoly_filmu"),
    path(
        "film/<int:pk>/ulubiony/",
        views.przelacz_ulubiony,
        name="przelacz_ulubiony",
    ),
    path("film/<int:pk>/ocen/", views.ocen_film, name="ocen_film"),
    path(
        "film/<int:pk>/komentarz/",
        views.dodaj_komentarz,
        name="dodaj_komentarz",
    ),
    path(
        "komentarz/<int:pk>/usun/",
        views.usun_komentarz,
        name="usun_komentarz",
    ),
]
