# XYZ University Travel Partner

Verified XYZ University students going to the same place find each other and split a cab or auto fare.

## Requirements
Python 3.10+, PostgreSQL, Git

## Backend setup (Windows PowerShell)

1. Clone the repo:

       git clone https://github.com/bhavithasridevarakonda/xyz-travel-partner.git
       cd xyz-travel-partner\backend

2. In pgAdmin, create a database named `xyz_travel`.

3. Create the virtual environment and install packages:

       python -m venv .venv
       Set-ExecutionPolicy -Scope Process RemoteSigned
       .venv\Scripts\Activate.ps1
       python -m pip install -r requirements.txt

4. Create your settings file:

       Copy-Item .env.example .env
       python -c "import secrets; print(secrets.token_urlsafe(50))"

   In `.env`, put the printed key in `DJANGO_SECRET_KEY` and your PostgreSQL password in `DB_PASSWORD`. Never commit `.env`.

5. Set up the database and run:

       python manage.py migrate
       python manage.py createsuperuser
       python manage.py import_students sample_students.csv
       python manage.py seed_data --password YOUR_DEMO_PASSWORD
       python manage.py runserver

Admin page: http://127.0.0.1:8000/admin/

## Testing from a phone
Connect the phone and laptop to the same Wi-Fi. Add the laptop's IP address to `DJANGO_ALLOWED_HOSTS` in `.env` (comma separated), then run:

    python manage.py runserver 0.0.0.0:8000

## Team rules
- Only the database owner changes models and migrations. Ask first.
- Work on your own branch.
- After pulling, run `python manage.py migrate`.
- Use fake data only.

## Notes for API developers
- Create users with `User.objects.create_user(...)`.
- Login must reject unverified users.
- Check female-only, past-date and duplicate rules on the server.
- When a member leaves, set their ACCEPTED request to WITHDRAWN and their Participant row to inactive.
- Places are listed in `backend/trips/places.py`.