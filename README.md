# Medical Records

A simple web app for keeping patient information and treatment history. Built with **Django** as a learning project.

> **Fake data only.** This project is for learning. It is not ready for real patient data, and this repo is public, so never put real information in it.

<!-- Add screenshots here, e.g. ![Patient list](docs/screenshot-patients.png) -->

## What it does

- **Login** with a username and password (passwords are hashed before they are stored)
- **User management** with roles: admin, doctor, nurse, pharmacist, technician, clerk
- **Patient management**: add, view, edit and delete patients (name, date of birth, gender, allergies, person in charge)
- **Treatment records** for each patient (date, symptoms, diagnosis, treatment, notes)

## Data model

| Table | What it stores |
|---|---|
| `User` | People who use the system (username, name, password, role) |
| `Patient` | Patients (ID, name, date of birth, gender, allergies, person in charge) |
| `MedicalRecord` | One treatment visit for one patient |

One patient can have many records, and one user can look after many patients.

## Run it locally

You need Python 3 (3.10 or newer is a safe choice).

```bash
# 1) Create a virtual environment and install Django
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install django

# 2) Create the database (SQLite)
python manage.py migrate

# 3) Create the first user (role: admin)
python manage.py shell
```

Inside the shell:

```python
from main.models import User
u = User(username="admin", first_name="Admin", last_name="Test", role="admin")
u.set_password("choose-your-own-password")
u.save()
exit()
```

Then start the server and open <http://127.0.0.1:8000/login/>:

```bash
python manage.py runserver
```

> To open the site from another device on your network, add that machine's IP to `ALLOWED_HOSTS` in `medical_record/settings.py`.

## Project layout

```
medical_record/   project settings and root URLs
main/             data models and logic for users, patients and records
home/             web pages (templates)
templates/        base template (base.html)
static/           CSS and JavaScript
docs/slides.html  slides explaining how this project follows Django MVT
```

For a walkthrough of how the project is organized, open [`docs/slides.html`](docs/slides.html).

## Before using this for anything real

- Move `SECRET_KEY` out of the code and read it from an environment variable
- Turn off `DEBUG` when deploying
- Add a `requirements.txt` so others can install the same packages

Further reading: [Django deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
