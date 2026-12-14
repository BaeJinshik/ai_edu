from .base import *  # noqa: F403, F401

DEBUG = True

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Wagtail 5.x에서 BASE_URL이 WAGTAILADMIN_BASE_URL로 바뀌었다(관리 화면 밖의 관리 URL · 알림 메일용)
WAGTAILADMIN_BASE_URL = 'http://localhost:8000'

ALLOWED_HOSTS = ['*']
