# DeThri — Investment & Crypto Wallet Platform

Django (Python) + SQLite backend, HTML templates styled with Tailwind CSS, and plain JavaScript.

## Architecture Overview
| App | Job |
|---|---|
| `accounts` | Email / Reg-No (`DTH-YYYY-NNNN`) sign-up & login for Naira Savings, email password recovery with a 4-hour transaction lock, roles (`customer`, `admin`, `compliance`), KYC upload & review, linked bank profile |
| `crypto` | Legacy crypto models retained for compatibility; crypto investment accounts are disabled and wallet routes reject access |
| `plans` | 5 investment/savings plans (Regular 10%, Locked 15%, Target 11%, Fixed 20%, Group Ajo 8%) via `python manage.py seed_plans` |
| `investments` | Investment holdings, manually confirmed bank transfer tracking (`Processing` → `Complete`), unified dashboard, unified transaction history, daily `process_maturities` job |
| `ledger` | Append-only record of every investment transfer, daily interest credit, withdrawal, and crypto transaction |
| `payouts` | Operations desk (`/manage/`) to approve KYC and mark investment transfers, crypto transactions, and withdrawals as `Complete` |

## Setup (Local SQLite)
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_plans
python manage.py createsuperuser
python manage.py runserver
```

Bank transfer account details are currently intentionally unavailable in the app.
Investment transfers remain pending until an administrator confirms them.

## Production environment

Set deployment environment variables rather than relying on development defaults:

- `DJANGO_SECRET_KEY`: a randomly generated secret of at least 50 characters.
- `DJANGO_DEBUG=0`
- `DJANGO_ALLOWED_HOSTS`: comma-separated production hostnames.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: comma-separated HTTPS origins.
- `DB_ENGINE=mysql` and the `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and `DB_HOST` database settings (`DB_PORT` is optional). Production startup rejects SQLite because serverless filesystems are not persistent.
- Configure a real email backend using `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and `DEFAULT_FROM_EMAIL`; production startup rejects the console backend.

With `DEBUG` disabled, Django enforces HTTPS redirects, secure session and CSRF
cookies, and one-year HSTS by default. The deployment must serve the site over
HTTPS and, when TLS terminates at a reverse proxy, forward
`X-Forwarded-Proto: https`. Do not enable HSTS until HTTPS is working for the
production hostname.

Vercel detects this Django project from `manage.py`, uses its WSGI/ASGI entry
point, and collects static files when `STATIC_ROOT` is configured. Set the
production environment variables in the deployment platform; do not rely on
the checked-in local `.env` file.

Configure `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, and `EMAIL_HOST_PASSWORD`
in `.env` to deliver password-reset links to users. If `EMAIL_HOST` is empty,
Django prints email content to the development server console instead.

## Production configuration

Configure these values in the deployment platform, not in the checked-in
example file:

- `DJANGO_DEBUG=0`
- `DJANGO_SECRET_KEY`: a randomly generated secret with at least 50 characters.
- `DJANGO_ALLOWED_HOSTS`: comma-separated production hostnames.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: comma-separated HTTPS origins.
- `DB_ENGINE=sqlite`; optionally set `SQLITE_DB_PATH` to the SQLite file path.
- Configure a real email backend; production startup rejects the console backend.
- Set `SITE_URL` to the site's canonical HTTPS origin.

When `DEBUG` is disabled, HTTPS redirects, secure cookies, and HSTS are enabled
by default. If TLS terminates at a reverse proxy, ensure it forwards
`X-Forwarded-Proto: https`.

SQLite is suitable only when the host provides a persistent writable disk. The
Vercel default database path is `/tmp/db.sqlite3`, which is temporary and
instance-local; data can disappear or diverge between function instances. This
is not safe for a real banking application. Uploaded KYC files under `MEDIA_ROOT`
also need durable storage and may be lost or unwritable on Vercel. Use a host
with persistent storage for both the database and uploads, or select durable
database/object-storage services before accepting real accounts or transactions.
Vercel may be used only for disposable testing with the explicit expectation of
data loss.

For a persistent-disk deployment, run `python manage.py migrate` and
`python manage.py seed_plans` as part of deployment, and back up the SQLite
file securely. Do not commit `.env` or `db.sqlite3`.
