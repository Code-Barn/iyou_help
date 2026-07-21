from config.settings.base import *  # noqa: F401,F403

DEBUG = False

ALLOWED_HOSTS = [
    "help.iyou.me",
    ".help.iyou.me",
]

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
