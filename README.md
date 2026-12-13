# Roomio

Roomio is a Django hostel-management application for students and property
owners.

## Project layout

- `config/` contains Django settings, root URL routing, and WSGI/ASGI entrypoints.
- `students/`, `owners/`, `rooms/`, `payments/`, `complaints/`, `gatepasses/`,
  and `mess/` contain feature-specific Django code and migrations.
- `templates/` contains the shared HTML templates.
- `static/` contains CSS, JavaScript, and image assets.
- `manage.py` is the Django command-line entrypoint.

## Run locally (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The homepage is available at <http://127.0.0.1:8000/>.

## Run checks and tests

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```
