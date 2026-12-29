# DeThri — Investment & Crypto Wallet Platform

Django (Python) + SQLite/MySQL backend, HTML templates styled with Tailwind CSS, and plain JavaScript.

## Architecture Overview
| App | Job |
|---|---|
| `accounts` | Email / Reg-No (`DTH-YYYY-NNNN`) sign-up & login for Naira Savings, email password recovery with a 4-hour transaction lock, roles (`customer`, `admin`, `compliance`), KYC upload & review, linked bank profile |
| `crypto` | Shared Bitcoin and USDT-on-TON deposit addresses and send / receive workflows for existing Crypto Investment accounts |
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
python manage.py makemigrations accounts plans ledger investments crypto
python manage.py migrate
python manage.py seed_plans
python manage.py createsuperuser
python manage.py runserver
```

For MySQL in production, set `DB_ENGINE=mysql` and database credentials in `.env`.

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

### MySQL setup

Run the database setup script once using a MySQL administrator account:

```powershell
mysql -u root -p < dethri_mysql_setup.sql
```

The script creates the `dethri` database and `dethri_app` user. Replace
`a-strong-password` in both [dethri_mysql_setup.sql](dethri_mysql_setup.sql) and
`.env` before using the application outside local development.

Then configure `.env` with `DB_ENGINE=mysql` and apply the Django migrations:

```powershell
python manage.py migrate
python manage.py seed_plans
python manage.py createsuperuser
python manage.py runserver
```
