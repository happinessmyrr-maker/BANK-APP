# DeThri — Investment & Crypto Wallet Platform

Django (Python) + SQLite/MySQL backend, HTML templates styled with Tailwind CSS, and plain JavaScript.

## Architecture Overview
| App | Job |
|---|---|
<<<<<<< HEAD
| `accounts` | Email / Reg-No (`DTH-YYYY-NNNN`) sign-up & login, Naira or Crypto investment selection, email password recovery with a 4-hour transaction lock, roles (`customer`, `admin`, `compliance`), KYC upload & review, linked bank profile |
| `crypto` | Shared Bitcoin and USDT-on-TON deposit addresses for Crypto Investment accounts, Crypto Send & Receive workflows, transaction ledger (`Processing` / `Complete`) |
| `plans` | 5 investment/savings plans (Regular 10%, Locked 15%, Target 11%, Fixed 20%, Group Ajo 8%) via `python manage.py seed_plans` |
| `investments` | Investment holdings, manually confirmed bank transfer tracking (`Processing` → `Complete`), unified dashboard, unified transaction history, daily `process_maturities` job |
| `ledger` | Append-only record of every investment transfer, daily interest credit, withdrawal, and crypto transaction |
=======
| `accounts` | Email / Reg-No (`DTH-YYYY-NNNN`) sign-up & login, roles (`customer`, `admin`, `compliance`), KYC upload & review, linked bank profile |
| `crypto` | Unique per-user multi-asset wallet addresses (`USDT` TRC20, `BTC`, `ETH`, `SOL`), Crypto Send & Receive workflows, transaction ledger (`Processing` / `Complete`) |
| `plans` | 5 investment/savings plans (Regular 10%, Locked 15%, Target 11%, Fixed 20%, Group Ajo 8%) via `python manage.py seed_plans` |
| `investments` | Investment holdings, corporate account transfer tracking (`Processing` → `Complete`), unified dashboard, unified transaction history, daily `process_maturities` job |
| `ledger` | Append-only record of every investment transfer, daily interest credit, withdrawal, and crypto transaction |
| `payments` | Paystack webhook handler confirming investment account transfers from `Processing` to `Complete` |
>>>>>>> ea32552 (MAIN)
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
<<<<<<< HEAD
<<<<<<< HEAD

Bank transfer account details are currently intentionally unavailable in the app.
Investment transfers remain pending until an administrator confirms them.

Configure `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, and `EMAIL_HOST_PASSWORD`
in `.env` to deliver password-reset links to users. If `EMAIL_HOST` is empty,
Django prints email content to the development server console instead.
=======
>>>>>>> 3623f31 (Edit)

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
<<<<<<< HEAD
=======
>>>>>>> ea32552 (MAIN)
=======
>>>>>>> 3623f31 (Edit)
