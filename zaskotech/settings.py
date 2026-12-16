
import os
from pathlib import Path
from email.utils import formataddr, parseaddr

import dj_database_url

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
#BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_dotenv_file(env_path):
    if not env_path.exists():
        return

    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        if line.startswith("export "):
            line = line[7:].strip()

        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key and key not in os.environ:
            os.environ[key] = value


# The checked-in/local .env is useful for development, but must never override
# Vercel's production environment configuration.
if not os.environ.get('VERCEL') and not os.environ.get('VERCEL_ENV'):
    _load_dotenv_file(BASE_DIR / ".env")


def _email_address(value, fallback=''):
    """
    Accept either a raw address or a "Name <email@example.com>" value.
    """
    _, address = parseaddr((value or '').strip())
    return address or (value or '').strip() or fallback



# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-p(5*+e++5$til$w6mmn-@4tncnpku#c&%vei%ev%3(0b046dio')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'

# Render terminates TLS before forwarding requests to Django. These settings
# keep canonical URLs HTTPS and prevent redirect loops behind Cloudflare.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = True
SECURE_SSL_REDIRECT = os.environ.get(
    'SECURE_SSL_REDIRECT', 'False' if DEBUG else 'True'
).lower() == 'true'
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = int(os.environ.get('SECURE_HSTS_SECONDS', '0' if DEBUG else '31536000'))
SECURE_HSTS_INCLUDE_SUBDOMAINS = SECURE_HSTS_SECONDS > 0
SECURE_HSTS_PRELOAD = SECURE_HSTS_SECONDS >= 31536000

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        'ALLOWED_HOSTS',
        'www.zaskotechsolutions.co.ke,zaskotechsolutions.co.ke,bytebridge-technologies.onrender.com,localhost,127.0.0.1'
    ).split(',')
    if host.strip()
]

# Public origin used for canonical links and XML sitemaps. Set SITE_URL in the
# deployment environment when the site is served from a custom domain.
SITE_URL = os.environ.get(
    'SITE_URL',
    'https://www.zaskotechsolutions.co.ke',
).rstrip('/')
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        'CSRF_TRUSTED_ORIGINS',
        f'{SITE_URL},https://bytebridge-technologies.onrender.com',
    ).split(',')
    if origin.strip()
]


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'zaskoapp',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

]

ROOT_URLCONF = 'zaskotech.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': ['templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'zaskotech.context_processors.site_meta',
            ],
        },
    },
]

WSGI_APPLICATION = 'zaskotech.wsgi.application'


# Database
# Vercel/Postgres integrations may expose DATABASE_URL, POSTGRES_URL, or
# POSTGRES_PRISMA_URL. SQLite is intentionally retained only as a local
# development fallback because Vercel's filesystem is not a writable database.
def _clean_database_url(value):
    """Remove whitespace/outer quotes commonly copied into deployment vars."""
    return (value or '').strip().strip('"').strip("'")


DATABASE_URL = (
    _clean_database_url(os.environ.get('DATABASE_URL'))
    or _clean_database_url(os.environ.get('POSTGRES_URL'))
    or _clean_database_url(os.environ.get('POSTGRES_PRISMA_URL'))
)
if DATABASE_URL:
    DATABASES = {
        'default': dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            ssl_require=not DEBUG,
        )
    }
else:
    # SQLite does not understand PostgreSQL's sslmode connection option.
    DATABASES = {
        'default': dj_database_url.parse(
            f'sqlite:///{BASE_DIR / "db.sqlite3"}',
            conn_max_age=600,
        )
    }


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = '/static/'

STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

STATICFILES_DIRS = [
    BASE_DIR / "static"
]

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
WHITENOISE_MAX_AGE = 31536000
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}


# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Email configuration
# Resend API powers outbound email. No SMTP settings are used.
RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '').strip()
RESEND_FROM_NAME = os.environ.get('RESEND_FROM_NAME', 'ByteBridge Technologies').strip() or 'ByteBridge Technologies'
RESEND_FROM_EMAIL = _email_address(
    os.environ.get('RESEND_FROM_EMAIL', ''),
    'notifications@cukcu.org',
)
RESEND_TIMEOUT = int(os.environ.get('RESEND_TIMEOUT', '30'))

DEFAULT_FROM_EMAIL = formataddr((RESEND_FROM_NAME, RESEND_FROM_EMAIL))

BOOKING_NOTIFICATION_EMAIL = _email_address(
    os.environ.get('BOOKING_NOTIFICATION_EMAIL', ''),
    'askzeph20@gmail.com',
)
BOOKING_COPY_TO_CUSTOMER = os.environ.get('BOOKING_COPY_TO_CUSTOMER', 'False').lower() == 'true'
