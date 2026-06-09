from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Komentarz, Ocena


class RejestracjaForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adres e-mail")
    first_name = forms.CharField(required=False, label="Imię")
    last_name = forms.CharField(required=False, label="Nazwisko")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "password1",
            "password2",
        )


class ProfilForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name")
        labels = {
            "username": "Nazwa użytkownika",
            "email": "Adres e-mail",
            "first_name": "Imię",
            "last_name": "Nazwisko",
        }


class OcenaForm(forms.ModelForm):
    class Meta:
        model = Ocena
        fields = ("wartosc",)
        labels = {"wartosc": "Twoja ocena"}
        widgets = {
            "wartosc": forms.Select(
                choices=[(i, f"{i}/10") for i in range(1, 11)]
            )
        }


class KomentarzForm(forms.ModelForm):
    class Meta:
        model = Komentarz
        fields = ("tresc",)
        labels = {"tresc": "Dodaj komentarz"}
        widgets = {
            "tresc": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Napisz, co sądzisz o tym filmie...",
                }
            )
        }
