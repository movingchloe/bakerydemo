from .base import *  # noqa: F403, F401

DEBUG = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# BASE_URL required for notification emails
BASE_URL = 'http://localhost:8000'
WAGTAILADMIN_BASE_URL = BASE_URL  # Wagtail 3+: BASE_URL의 새 이름

ALLOWED_HOSTS = ['*']
