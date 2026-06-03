import os
from .base import *  # noqa

ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get('CSRF_TRUSTED_ORIGINS', 'https://ref-free-health.up.railway.app').split(',')
    if origin.strip()
]

DEBUG = False

# Railway 已经处理 HTTPS，不需要 Django 再重定向
SECURE_SSL_REDIRECT = False  # ← 改这里

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True