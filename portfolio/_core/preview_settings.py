"""Local preview and test settings for the redesign branch.

Never used in production (gunicorn runs _core.settings). No production
credentials, analytics storage, Redis or real mail delivery are needed.

    venv/bin/python manage.py runserver 127.0.0.1:8037 --settings=_core.preview_settings
    venv/bin/python manage.py test --settings=_core.preview_settings
"""
import os

os.environ.setdefault('EMAIL_PORT', '587')
os.environ.setdefault('SECRET_KEY', 'local-visual-preview-only')

from .settings import *  # noqa: E402,F401,F403

DEBUG = True
ANALYTICS_ENABLED = False
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': '/tmp/vgc-preview-v3.sqlite3'}}
CACHES = {
    'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'},
    'analytics': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'},
}
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}
TURNSTILE_SECRET = ''
TURNSTILE_SITEKEY = ''
