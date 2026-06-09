from django.contrib import admin

from .models import Film, HistoriaOgladania, Kategoria, Komentarz, Ocena, Ulubiony


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = (
        "tytul",
        "rok_produkcji",
        "gatunek",
        "czas_trwania",
        "data_dodania",
    )
    list_filter = ("gatunek", "kategorie", "rok_produkcji")
    search_fields = ("tytul", "opis", "gatunek")
    filter_horizontal = ("kategorie",)


@admin.register(Kategoria)
class KategoriaAdmin(admin.ModelAdmin):
    search_fields = ("nazwa",)


@admin.register(Komentarz)
class KomentarzAdmin(admin.ModelAdmin):
    list_display = ("film", "uzytkownik", "data_dodania")
    search_fields = ("tresc", "film__tytul", "uzytkownik__username")


@admin.register(Ocena)
class OcenaAdmin(admin.ModelAdmin):
    list_display = ("film", "uzytkownik", "wartosc", "data_aktualizacji")
    list_filter = ("wartosc",)


admin.site.register(Ulubiony)
admin.site.register(HistoriaOgladania)

admin.site.site_header = "Administracja StreamZone"
admin.site.site_title = "StreamZone"
