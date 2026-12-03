# The Tech Ecosystem RSVP

A recurring-event RSVP application built with Django. RSVP and hackathon entries are intended to remain separate applications, with shared infrastructure such as accounts, email, and deployment services where useful.

## Deploy on Render + Neon (free tiers)

1. Push this directory to a GitHub repository you control. Do not commit `.env` or credentials.
2. Create a Neon Postgres database and copy its connection string.
3. In Render, create a Blueprint from the repository and use `render.yaml`.
4. Set `SITE_URL` to the public Render service URL and `DATABASE_URL` to the Neon connection string.
5. For Gmail confirmations, configure Google 2-Step Verification and create an app password if permitted. Enter it in Render's `EMAIL_HOST_PASSWORD` secret. Do not commit or share that secret. If app passwords are unavailable, configure a transactional email provider instead.
6. Deploy. `build.sh` collects static assets, migrates the database, and publishes the prefilled 2026 event. Register a test attendee and confirm the email arrives before promoting the URL.

The free Render web service can sleep when idle; its filesystem is ephemeral. PostgreSQL is external so registrations persist through service restarts. First visits after idle may be slow. Free provider terms and limits can change.

## Local development

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_tech_ecosystem
python manage.py runserver
```

The seed command creates a draft by default. Use `python manage.py seed_tech_ecosystem --publish` only when you want public registration enabled.
