
"""Django settings for DeThri (Investment & Crypto Wallet platform)."""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

if os.environ.get("VERCEL") != "1" and os.environ.get("DJANGO_DEBUG") != "0":
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")

DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set when DEBUG is disabled.")
    SECRET_KEY = "dev-insecure-dethri-key-change-in-production"
elif not DEBUG and (
    len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.startswith("django-insecure-")
):
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be a strong, randomly generated value.")


def _env_flag(name, default):
    return os.environ.get(name, "1" if default else "0") == "1"


SECURE_SSL_REDIRECT = _env_flag("SECURE_SSL_REDIRECT", not DEBUG)
SESSION_COOKIE_SECURE = _env_flag("SESSION_COOKIE_SECURE", not DEBUG)
CSRF_COOKIE_SECURE = _env_flag("CSRF_COOKIE_SECURE", not DEBUG)
SECURE_HSTS_SECONDS = int(
    os.environ.get("SECURE_HSTS_SECONDS", "31536000" if not DEBUG else "0")
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = _env_flag("SECURE_HSTS_INCLUDE_SUBDOMAINS", False)
SECURE_HSTS_PRELOAD = _env_flag("SECURE_HSTS_PRELOAD", False)
if _env_flag("DJANGO_USE_X_FORWARDED_PROTO", not DEBUG):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Allowed domains
_raw_hosts = os.environ.get(
    "DJANGO_ALLOWED_HOSTS",
    "127.0.0.1,localhost,bank-app-six-alpha.vercel.app,bank-app-git-dethri-austech.vercel.app"
)

ALLOWED_HOSTS = [
    host.strip()
    for host in _raw_hosts.split(",")
    if host.strip()
]

# CSRF trusted origins
_raw_origins = os.environ.get(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    "https://bank-app-six-alpha.vercel.app,https://bank-app-git-dethri-austech.vercel.app"
)

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in _raw_origins.split(",")
    if origin.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "accounts",
    "plans",
    "investments",
    "crypto",
    "ledger",
    "payments",
    "payouts",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "accounts.middleware.InactivityLogoutMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "dethri.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "dethri.context_processors.app_settings",
            ],
        },
    },
]

WSGI_APPLICATION = "dethri.wsgi.application"
ASGI_APPLICATION = "dethri.asgi.application"

# Database configuration
DB_ENGINE = os.environ.get("DB_ENGINE", "sqlite").lower()
if DB_ENGINE not in {"mysql", "sqlite"}:
    raise ImproperlyConfigured("DB_ENGINE must be either 'mysql' or 'sqlite'.")
if not DEBUG and DB_ENGINE != "mysql":
    raise ImproperlyConfigured("Production deployments must use a persistent MySQL database.")
if not DEBUG:
    missing_database_settings = [
        name
        for name in ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST")
        if not os.environ.get(name)
    ]
    if missing_database_settings:
        raise ImproperlyConfigured(
            "Set production database environment variables: "
            + ", ".join(missing_database_settings)
        )

if DB_ENGINE == "mysql":
    try:
        import pymysql
        pymysql.install_as_MySQLdb()
    except ImportError as exc:
        raise ImproperlyConfigured("PyMySQL is required when DB_ENGINE=mysql.") from exc

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.environ.get("DB_NAME", "dethri"),
            "USER": os.environ.get("DB_USER", "dethri_app"),
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
            "PORT": os.environ.get("DB_PORT", "3306"),
            "OPTIONS": {"charset": "utf8mb4"},
            "CONN_MAX_AGE": 60,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            "CONN_MAX_AGE": 60,
        }
    }

AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "investments:dashboard"
LOGOUT_REDIRECT_URL = "accounts:login"

INACTIVITY_TIMEOUT_SECONDS = 60
SESSION_SAVE_EVERY_REQUEST = True

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"
    },
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"

USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Platform configuration
DEPOSITS_OPEN = os.environ.get("DEPOSITS_OPEN", "1") == "1"

SITE_URL = os.environ.get(
    "SITE_URL",
    "https://bank-app-git-dethri-austech.vercel.app"
)

PAYSTACK_SECRET_KEY = os.environ.get("PAYSTACK_SECRET_KEY", "")

CORPORATE_BANK_NAME = os.environ.get(
    "CORPORATE_BANK_NAME", "Providus Bank"
)

CORPORATE_ACCOUNT_NAME = os.environ.get(
    "CORPORATE_ACCOUNT_NAME", "DeThri Technologies Ltd"
)

CORPORATE_ACCOUNT_NUMBER = os.environ.get(
    "CORPORATE_ACCOUNT_NUMBER", "5401928374"
)

# Email configuration
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")

if EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
    EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
    EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1") == "1"
else:
    EMAIL_BACKEND = os.environ.get(
        "EMAIL_BACKEND",
        "django.core.mail.backends.console.EmailBackend"
    )

if not DEBUG and EMAIL_BACKEND == "django.core.mail.backends.console.EmailBackend":
    raise ImproperlyConfigured("Configure a production email backend before deploying.")

DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL",
    "DeThri Security <no-reply@dethri.tech>"
)

MIN_INVEST_NGN = 5000
PASSWORD_CHANGE_LOCK_HOURS = 4

# Google OAuth2
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
