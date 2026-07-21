import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-CHANGE-ME-IN-PRODUCTION-a8f3k2m9x1b7",
)

DEBUG = False

ALLOWED_HOSTS: list[str] = []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "mozilla_django_oidc",
    "apps.core",
    "apps.aid",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.geographic.GeographicRoutingMiddleware",
    "mozilla_django_oidc.middleware.SessionRefresh",
]

ROOT_URLCONF = "config.urls"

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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTHENTICATION_BACKENDS = [
    "apps.core.auth.MyOIDCAuthenticationBackend",
]

# ---------------------------------------------------------------------------
# OIDC — delegates ALL identity tracking to iyou_idp
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = "auth.User"

OIDC_RP_SIGN_ALGO = "RS256"
OIDC_RP_CLIENT_ID = os.environ.get("OIDC_RP_CLIENT_ID", "iyou-help")
OIDC_RP_CLIENT_SECRET = os.environ.get("OIDC_RP_CLIENT_SECRET", "")
OIDC_OP_AUTHORIZATION_ENDPOINT = os.environ.get(
    "OIDC_OP_AUTHORIZATION_ENDPOINT",
    "http://127.0.0.1:9001/o/authorize/",
)
OIDC_OP_TOKEN_ENDPOINT = os.environ.get(
    "OIDC_OP_TOKEN_ENDPOINT",
    "http://127.0.0.1:9001/o/token/",
)
OIDC_OP_USER_ENDPOINT = os.environ.get(
    "OIDC_OP_USER_ENDPOINT",
    "http://127.0.0.1:9001/o/userinfo/",
)
OIDC_OP_JWKS_ENDPOINT = os.environ.get(
    "OIDC_OP_JWKS_ENDPOINT",
    "http://127.0.0.1:9001/.well-known/jwks.json",
)
OIDC_OP_LOGOUT_URL = os.environ.get(
    "OIDC_OP_LOGOUT_URL",
    "http://127.0.0.1:9001/o/logout/",
)
OIDC_REDIRECT_URL = os.environ.get(
    "OIDC_REDIRECT_URL",
    "http://localhost:8000/oidc/callback/",
)
OIDC_STORE_ACCESS_TOKEN = True
OIDC_STORE_ID_TOKEN = True
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"

# ---------------------------------------------------------------------------
# Cookie Isolation — prevent cross-subdomain bleeding
# ---------------------------------------------------------------------------
HELP_SESSION_COOKIE_NAME = "helper_sessionid"
HELP_CSRF_COOKIE_NAME = "helper_csrftoken"
SESSION_COOKIE_NAME = "helper_sessionid"
CSRF_COOKIE_NAME = "helper_csrftoken"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# ---------------------------------------------------------------------------
# Geographic Domain — right-to-left hostname parsing
# ---------------------------------------------------------------------------
HELP_BASE_DOMAIN = os.environ.get("HELP_BASE_DOMAIN", "help.iyou.me")
HELP_DEFAULT_GEOGRAPHIC_SCOPE = os.environ.get(
    "HELP_DEFAULT_GEOGRAPHIC_SCOPE", "global"
)

# ---------------------------------------------------------------------------
# Security Headers
# ---------------------------------------------------------------------------
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# ---------------------------------------------------------------------------
# Zero Custody Enforcement — runtime guard
# CUSTODIAL_FIELDS_FORBIDDEN must never be introduced into any model.
# ---------------------------------------------------------------------------
CUSTODIAL_FIELDS_FORBIDDEN = [
    "commission",
    "credit_ledger",
    "fiat_balance",
    "transaction_fee",
    "internal_transfer",
    "asset_custody",
]
