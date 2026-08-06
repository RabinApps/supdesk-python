"""Minimal Django settings for the SupDesk example project.

Run with::

    SUPDESK_API_KEY=sk_live_... python manage.py runserver

This example makes no database use, so ``DATABASES`` stays empty and no
``migrate`` is needed.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-example-key-change-me"

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

INSTALLED_APPS = [
    "supdesk_app",
]

MIDDLEWARE = []

ROOT_URLCONF = "supdesk_example.urls"

TEMPLATES = []

WSGI_APPLICATION = "supdesk_example.wsgi"

DATABASES = {}

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
