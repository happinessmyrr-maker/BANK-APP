"""Django settings for DeThri (Investment & Crypto Wallet platform)."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

if os.environ.get('VERCEL') != '1' and os.environ.get('DJANGO_DEBUG') != '0':
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / '.env')

from django.core.exceptions import ImproperlyConfigured


DEBUG = os.environ.get('DJANGO_DEBUG', '0') == '1'
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured('DJANGO_SECRET_KEY must be set when DEBUG is disabled.')
    SECRET_KEY = 'dev-insecure-dethri-key-change-in-production'
elif not DEBUG and (
    len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.startswith('django-insecure-')
):
    raise ImproperlyConfigured('DJANGO_SECRET_KEY must be a strong, randomly generated value.')


def _env_flag(name, default):
    return os.environ.get(name, '1' if default else '0') == '1'


_raw_hosts = os.environ.get(
    'DJANGO_ALLOWED_HOSTS',
    '127.0.0.1,localhost' if DEBUG else '',
)
if not _raw_hosts.strip() and not DEBUG:
    raise ImproperlyConfigured('Set DJANGO_ALLOWED_HOSTS for production.')
ALLOWED_HOSTS = [h.strip() for h in _raw_hosts.split(',') if h.strip()]

_raw_origins = os.environ.get(
    'DJANGO_CSRF_TRUSTED_ORIGINS',
    'http://localhost:8000,http://127.0.0.1:8000' if DEBUG else '',
)
if not _raw_origins.strip() and not DEBUG:
    raise ImproperlyConfigured('Set DJANGO_CSRF_TRUSTED_ORIGINS for production.')
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in _raw_origins.split(',') if origin.strip()]

SECURE_SSL_REDIRECT = _env_flag('SECURE_SSL_REDIRECT', not DEBUG)
SESSION_COOKIE_SECURE = _env_flag('SESSION_COOKIE_SECURE', not DEBUG)
CSRF_COOKIE_SECURE = _env_flag('CSRF_COOKIE_SECURE', not DEBUG)
SECURE_HSTS_SECONDS = int(os.environ.get('SECURE_HSTS_SECONDS', '31536000' if not DEBUG else '0'))
SECURE_HSTS_INCLUDE_SUBDOMAINS = _env_flag('SECURE_HSTS_INCLUDE_SUBDOMAINS', False)
SECURE_HSTS_PRELOAD = _env_flag('SECURE_HSTS_PRELOAD', False)
if _env_flag('DJANGO_USE_X_FORWARDED_PROTO', not DEBUG):
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    'crypto',
    'plans',
    'investments',
    'ledger',
    'payouts',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'accounts.middleware.InactivityLogoutMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'dethri.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'dethri.context_processors.app_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'dethri.wsgi.application'
ASGI_APPLICATION = 'dethri.asgi.application'

DB_ENGINE = os.environ.get('DB_ENGINE', 'sqlite').strip().lower()
if DB_ENGINE != 'sqlite':
    raise ImproperlyConfigured('Only SQLite is supported; set DB_ENGINE=sqlite.')

SQLITE_DB_PATH = os.environ.get('SQLITE_DB_PATH')
if not SQLITE_DB_PATH:
    SQLITE_DB_PATH = (
        '/tmp/db.sqlite3'
        if os.environ.get('VERCEL') == '1'
        else str(BASE_DIR / 'db.sqlite3')
    )

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': SQLITE_DB_PATH,
    }
}

AUTH_USER_MODEL = 'accounts.User'
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'investments:dashboard'
LOGOUT_REDIRECT_URL = 'accounts:login'
INACTIVITY_TIMEOUT_SECONDS = 60
SESSION_SAVE_EVERY_REQUEST = True

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Lagos'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

DEPOSITS_OPEN = os.environ.get('DEPOSITS_OPEN', '1') == '1'
SITE_URL = os.environ.get('SITE_URL', 'http://127.0.0.1:8000' if DEBUG else '')
if not SITE_URL and not DEBUG:
    raise ImproperlyConfigured('Set SITE_URL for production.')

# Email configuration
EMAIL_HOST = os.environ.get('EMAIL_HOST', '')
if EMAIL_HOST:
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
    EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
    EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
    EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', '1') == '1'
else:
    EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
if not DEBUG and EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
    raise ImproperlyConfigured('Configure a production email backend before deploying.')

DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'DeThri Security <no-reply@dethri.tech>')

MIN_INVEST_NGN = 5000
PASSWORD_CHANGE_LOCK_HOURS = 4

# Google OAuth2
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
