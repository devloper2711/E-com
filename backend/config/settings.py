"""
Django settings for config project.
"""

import importlib.util
import os
from pathlib import Path
from datetime import timedelta
from urllib.parse import parse_qs, unquote, urlparse

_HAS_WHITENOISE = importlib.util.find_spec('whitenoise') is not None

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(env_path: Path):
    """Load key=value pairs from .env into os.environ without overriding existing env vars."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding='utf-8').splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


_load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'techbazaar-enterprise-ecom-secret-key-prod-ready-hash')

_IS_VERCEL = bool(os.environ.get('VERCEL') or os.environ.get('VERCEL_ENV'))
_DEBUG_RAW = os.environ.get('DJANGO_DEBUG', os.environ.get('DEBUG', 'False' if _IS_VERCEL else 'True'))
DEBUG = _DEBUG_RAW.lower() in ('true', '1', 'yes')

_ALLOWED_HOSTS_RAW = os.environ.get('DJANGO_ALLOWED_HOSTS', os.environ.get('ALLOWED_HOSTS', '*'))
ALLOWED_HOSTS = [h.strip() for h in _ALLOWED_HOSTS_RAW.split(',') if h.strip()]
for _host_env in ('RENDER_EXTERNAL_HOSTNAME', 'RAILWAY_PUBLIC_DOMAIN', 'VERCEL_URL', 'VERCEL_PROJECT_PRODUCTION_URL'):
    _host_val = os.environ.get(_host_env, '').strip()
    if _host_val and _host_val not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_host_val)
if _IS_VERCEL and '.vercel.app' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append('.vercel.app')
if DEBUG and 'testserver' not in ALLOWED_HOSTS and '*' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append('testserver')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party
    'corsheaders',
    'rest_framework',
    'rest_framework_simplejwt',

    # Local Apps
    'accounts',
    'categories',
    'brands',
    'products',
    'inventory',
    'cart',
    'wishlist',
    'orders',
    'payments',
    'coupons',
    'reviews',
    'dashboard',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    *(['whitenoise.middleware.WhiteNoiseMiddleware'] if _HAS_WHITENOISE else []),
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

def _build_database_config():
    if _IS_VERCEL:
        database_url = (
            os.environ.get('DATABASE_URL_POOLED', '').strip()
            or os.environ.get('DATABASE_URL', '').strip()
            or os.environ.get('POSTGRES_URL', '').strip()
        )
    else:
        database_url = (
            os.environ.get('DATABASE_URL', '').strip()
            or os.environ.get('POSTGRES_URL', '').strip()
            or os.environ.get('DATABASE_URL_POOLED', '').strip()
        )
    conn_max_age = 0 if _IS_VERCEL else 600
    if database_url:
        parsed = urlparse(database_url)
        query_params = parse_qs(parsed.query)
        db_config = {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': unquote(parsed.path.lstrip('/')),
            'USER': unquote(parsed.username or ''),
            'PASSWORD': unquote(parsed.password or ''),
            'HOST': parsed.hostname or 'localhost',
            'PORT': str(parsed.port or 5432),
            'CONN_MAX_AGE': conn_max_age,
        }
        sslmode = query_params.get('sslmode', [os.environ.get('DB_SSLMODE', '').strip()])[0]
        if not sslmode and parsed.hostname and parsed.hostname.endswith('.neon.tech'):
            sslmode = 'require'
        if sslmode:
            db_config['OPTIONS'] = {'sslmode': sslmode}
        return db_config

    db_config = {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'techbazaar_db'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'CONN_MAX_AGE': conn_max_age,
    }
    db_sslmode = os.environ.get('DB_SSLMODE', '').strip()
    if db_sslmode:
        db_config['OPTIONS'] = {'sslmode': db_sslmode}
    return db_config


DATABASES = {
    'default': _build_database_config()
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

from config.storage import configure_cloudinary, is_cloudinary_configured

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
_USE_CLOUDINARY = is_cloudinary_configured()
if _USE_CLOUDINARY:
    configure_cloudinary()

_DEFAULT_FILE_STORAGE = (
    'config.storage.CloudinaryMediaStorage'
    if _USE_CLOUDINARY
    else 'django.core.files.storage.FileSystemStorage'
)
_STATICFILES_STORAGE = (
    'whitenoise.storage.CompressedStaticFilesStorage'
    if _HAS_WHITENOISE
    else 'django.contrib.staticfiles.storage.StaticFilesStorage'
)
STORAGES = {
    'default': {
        'BACKEND': _DEFAULT_FILE_STORAGE,
    },
    'staticfiles': {
        'BACKEND': _STATICFILES_STORAGE,
    },
}
MEDIA_URL = '/media/'
MEDIA_ROOT = (
    Path(os.environ.get('MEDIA_ROOT', '/tmp/techbazaar_media'))
    if (_IS_VERCEL and not _USE_CLOUDINARY)
    else (BASE_DIR / 'media')
)

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

_cors_origins = os.environ.get('CORS_ALLOWED_ORIGINS', '').strip()
_cors_regexes = os.environ.get('CORS_ALLOWED_ORIGIN_REGEXES', '').strip()
if _cors_origins or _cors_regexes:
    CORS_ALLOWED_ORIGINS = [o.strip() for o in _cors_origins.split(',') if o.strip()]
    CORS_ALLOWED_ORIGIN_REGEXES = [r.strip() for r in _cors_regexes.split(',') if r.strip()]
    CORS_ALLOW_ALL_ORIGINS = False
else:
    CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()
]
for _host_env in ('RENDER_EXTERNAL_HOSTNAME', 'RAILWAY_PUBLIC_DOMAIN', 'VERCEL_URL', 'VERCEL_PROJECT_PRODUCTION_URL'):
    _host_val = os.environ.get(_host_env, '').strip()
    if _host_val:
        _origin = f'https://{_host_val}'
        if _origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(_origin)

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = os.environ.get('SECURE_SSL_REDIRECT', 'False').lower() in ('true', '1', 'yes')
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'True').lower() in ('true', '1', 'yes')
    CSRF_COOKIE_SECURE = os.environ.get('CSRF_COOKIE_SECURE', 'True').lower() in ('true', '1', 'yes')
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'accounts.authentication.PasswordVersionJWTAuthentication',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 12,
    'DEFAULT_THROTTLE_CLASSES': (
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
        'rest_framework.throttling.ScopedRateThrottle',
    ),
    'DEFAULT_THROTTLE_RATES': {
        'anon': os.environ.get('THROTTLE_ANON', '200/minute'),
        'user': os.environ.get('THROTTLE_USER', '600/minute'),
        'auth': os.environ.get('THROTTLE_AUTH', '30/minute'),
    },
}

# Email Configuration (via Environment Variables)
EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = os.environ.get('EMAIL_HOST', '')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True').lower() in ('true', '1', 'yes')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'TechBazaar <support@techbazaar.in>')

# Google OAuth 2.0 Client ID
GOOGLE_OAUTH_CLIENT_ID = os.environ.get('GOOGLE_OAUTH_CLIENT_ID', '')
FRONTEND_URL = os.environ.get('FRONTEND_URL', '')

# Payment Gateway Configuration
RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID', '')
RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', '')
RAZORPAY_WEBHOOK_SECRET = os.environ.get('RAZORPAY_WEBHOOK_SECRET', '')
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', '')

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': False,
    'AUTH_HEADER_TYPES': ('Bearer',),
}
