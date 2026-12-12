# MIHub Hackathon Portal

A separate Django application for hackathon applications, challenge management, reviews, finalist selection and email updates to each team's nominated lead. Hackathon applicants do not need to RSVP for The Tech Ecosystem.

## Local preview

```sh
cd hackathon_portal
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_challenges
python manage.py createsuperuser
python manage.py runserver
```

Set `DEBUG=True` and `LOCAL_PREVIEW_MODE=True` in `.env` to preview the form outside the application window. The local default email backend prints messages to the terminal. Local preview addresses are `http://127.0.0.1:8000/` and `/admin/`.

## Railway deployment

Run the Hackathon portal as a separate Railway web service from the Tech Ecosystem app, connected to the same GitHub repository. Set the RSVP service root directory to `/` and the Hackathon service root directory to `/hackathon_portal`. See Railway's [monorepo guide](https://docs.railway.com/deployments/monorepo).

Hackathon service commands:

- Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Pre-deploy: `python manage.py migrate --noinput && python manage.py seed_challenges`
- Start: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- Healthcheck path: `/`

Railway runs the pre-deploy command before the new version starts; a failed migration or seed command stops deployment. See Railway's [pre-deploy command guide](https://docs.railway.com/deployments/pre-deploy-command). Because both apps share PostgreSQL, deploy them sequentially.

Set these variables on the Hackathon service. Do not commit `.env` files or share secrets in chat.

- `DEBUG=False`
- `SECRET_KEY`: a unique, long secret for this service
- `DATABASE_URL`: the same Neon/PostgreSQL URL used by the RSVP service, retaining its data and Django organizer accounts
- `ALLOWED_HOSTS`: the Hackathon public Railway domain, without `https://`
- `SITE_URL`: the Hackathon public HTTPS URL
- `GMAIL_BRIDGE_URL` and `GMAIL_BRIDGE_TOKEN`: the working values used by the RSVP service
- `DEFAULT_FROM_EMAIL`: the sender address authorized by the Gmail bridge
- `PROPOSAL_BUCKET`, `PROPOSAL_ENDPOINT_URL`, `PROPOSAL_REGION`, `PROPOSAL_ACCESS_KEY` and `PROPOSAL_SECRET_KEY`: credentials for a private Railway Bucket used for proposal PDFs

Production intentionally fails to start if database, public URL or email settings are missing. The application form remains closed until private proposal storage is configured and an organizer enables the application window in `/admin/`.

## How it works

- Teams apply independently from the RSVP app. One application supports 1–4 members aged 16–30, a selected challenge, project details and a required PDF proposal (up to 10 MB). No national ID is collected. Applicants under 18 must provide guardian contact and consent.
- The nominated team lead receives a receipt email, then updates when the application moves to under review, accepted, finalist, not selected or withdrawn. Changes to award or finalist recognition also send an email. Email failures are logged and shown in the admin; organizers can resend the latest status message.
- The MIHub organizer dashboard at `/admin/` manages challenges, review scores and notes, application status, finalist selection, prizes and the application window. Finalist status is capped at ten; the top three award slots cannot be duplicated.
- Reviewers can export selected applications to CSV. Restrict access to authorized reviewers and set a data-retention schedule before collecting real applicant information.
- Application records, member details (including dates of birth and guardian contacts), reviewer notes and proposal PDFs are retained until six calendar months after the programme end date. The current planned end date is 15 March 2027, making the initial cleanup date 15 September 2027. If the programme end date changes, update it in the Hackathon cycle settings; the cleanup command uses that date.
- `python manage.py purge_expired_applications` is a dry run. It reports the number of eligible applications but does not change data. After reviewing the count, `python manage.py purge_expired_applications --execute` permanently deletes eligible application records, member records and private proposal PDFs. Run it as a scheduled Railway command after the cleanup date, and review the dry-run output before the first execution.

## Current event settings

The application window is prefilled as **16 December 2026–17 January 2027**, closing at 11:59 p.m. WAT. It is disabled by default; an organizer must enable it after verifying the settings. The source challenge portfolio lists the programme period as 20 February–15 March 2027. The event location is MIHub, Yola, Adamawa State. Challenges and prize descriptions can be edited in admin; the seed command preserves organizer edits. The portal's proposed six-month application-data retention period ends on 15 September 2027 based on the planned programme end date; configure a scheduled cleanup run and confirm the data-retention terms are reflected in MIHub's privacy information before opening applications.

# Proposal file storage

Configure `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, and
`CLOUDINARY_API_SECRET` in the deployment environment to enable applications.
Hackathon proposals upload as authenticated Cloudinary raw assets under
`hackathon/proposals`; they have no public URL and are streamed only through
the staff-only organizer download view. On Cloudinary's free plan, confirm that
PDF delivery is enabled in the product environment's Security settings.
Keep the API secret in the host's secret-variable manager; do not commit it.

The existing S3-compatible proposal storage variables remain supported as a
fallback for deployments that have not switched to Cloudinary.
