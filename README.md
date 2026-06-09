# StreamZone

Prosta platforma streamingowa wykonana w Django i SQLite. Umożliwia
przeglądanie oraz wyszukiwanie filmów, obsługę kont, ulubionych, ocen,
komentarzy i historii oglądania.

## Uruchomienie

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py utworz_demo
python manage.py runserver
```

Aplikacja będzie dostępna pod adresem `http://127.0.0.1:8000/`.
Panel administratora znajduje się pod `http://127.0.0.1:8000/admin/`.

Komenda `utworz_demo` tworzy przykładowe filmy oraz, jeśli jeszcze nie
istnieje, konto administracyjne:

- login: `admin`
- hasło: `admin12345`

Hasło należy zmienić po pierwszym zalogowaniu.

## Testy

```bash
python manage.py test
```
