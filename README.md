# The Tech Ecosystem RSVP

A recurring-event RSVP application built with Django. RSVP and hackathon entries remain separate applications, with shared infrastructure such as accounts, email, and deployment services where useful.

## Railway deployment

The production app is deployed on Railway and uses Neon PostgreSQL for RSVP records. Keep `.env` files and credentials out of Git.

The service needs a persistent volume for organizer image uploads. Railway service filesystems are ephemeral unless a volume is attached; without a volume, uploaded images could be lost on redeploy. Attach a volume to the Tech Ecosystem service at `/data`, then set `MEDIA_ROOT=/data/media`. The organizer upload field stays disabled in production until `MEDIA_ROOT` is configured. Uploaded images are served only when attached to published event content. Railway Buckets are private, so they would require a separate authenticated proxy to serve public speaker images; this app uses a volume instead.

The app builds static assets with `python manage.py collectstatic --noinput`. Deploy the new migration with the usual Django migration step: `python manage.py migrate --noinput`. Do not run a migration against production until Railway is ready to deploy this version.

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

For local image uploads, use `DEBUG=True`; media files are stored in the local `media/` directory. The seed command creates a draft by default. Use `python manage.py seed_tech_ecosystem --publish` only when you want public registration enabled.
