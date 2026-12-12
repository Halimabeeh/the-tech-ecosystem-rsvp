# The Tech Ecosystem RSVP

A recurring-event RSVP application built with Django. RSVP and hackathon entries remain separate applications, with shared infrastructure such as accounts, email, and deployment services where useful.

## Railway deployment

The production app is deployed on Railway and uses Neon PostgreSQL for RSVP records. Keep `.env` files and credentials out of Git.

Organizer speaker images are stored in Cloudinary. Set `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, and `CLOUDINARY_API_SECRET` as service variables in Railway. Keep the API secret in Railway's secret-variable manager; never commit it. The upload field stays disabled until all three settings are present. Images are stored under the `tech-ecosystem` prefix and are shown only when attached to published event content.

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
