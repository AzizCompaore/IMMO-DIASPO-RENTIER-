"""Hostinger deployment: shared throttles and isolated persistent storage."""
from .settings import *  # noqa: F403

DEBUG = False
SESSION_COOKIE_NAME = 'uriel_immo_session'
CSRF_COOKIE_NAME = 'uriel_immo_csrf'
SECURE_HSTS_SECONDS = 86400
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
STATIC_ROOT = Path('/data/static')
MEDIA_ROOT = Path('/data/media')
FILE_UPLOAD_PERMISSIONS = 0o600
FILE_UPLOAD_DIRECTORY_PERMISSIONS = 0o700
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.db.DatabaseCache', 'LOCATION': 'uriel_immo_cache'}}
REST_FRAMEWORK['NUM_PROXIES'] = 1
