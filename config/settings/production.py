from config.settings.base import *  # noqa: F401,F403
import os

DEBUG = False

ALLOWED_HOSTS = [
    "help.iyou.me",
    ".help.iyou.me",
]

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# ---------------------------------------------------------------------------
# Postgres — overrides SQLite default from base.py
# ---------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "help"),
        "USER": os.environ.get("DB_USER", "help"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}
