from .settings import *
from .settings import _env_bool
import os

SENTRY_ENVIRONMENT = 'development'

# import sentry_sdk
# from sentry_sdk.integrations.django import DjangoIntegration
#
# sentry_sdk.init(
#     dsn="http://af68f27ec9744ec3afb0c97ed4b77fc9@10.36.32.214:9000/2",
#     integrations=[DjangoIntegration()],
#     environment=SENTRY_ENVIRONMENT
# )


# SECURITY WARNING: keep the secret key used in production secret!
# SECRET_KEY se hereda de project.settings (variable DJANGO_SECRET_KEY).
DEBUG = _env_bool('DJANGO_DEBUG', 'True')  # en dev, debug activo por defecto


# Application definition

INSTALLED_APPS += [
    'debug_toolbar',
    # 'drf_yasg',
]

MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware', ]

# Database
# https://docs.djangoproject.com/en/3.0/ref/settings/#databases

CONN_MAX_AGE = 0

DATABASES = {
    # 'default': {
    #     'ENGINE': 'django.db.backends.postgresql',
    #     'NAME': 'django-base-db',
    #     'USER': 'postgres',
    #     'PASSWORD': 'postgres',
    #     'HOST': 'localhost',
    #     'PORT': '5432',
    #     'TEST': {
    #         'NAME': 'test-django-base-db',
    #     },
    # },
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'myDB.sqlite3'),
    }
}

# Django-Redis CACHE
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',
        #'LOCATION': 'redis://redis:6379',
        #'LOCATION': os.path.join(BASE_DIR, 'tmp_cache'),
        'LOCATION': os.path.join(BASE_DIR, 'django_cache'),
        'TIMEOUT': 3600, # segundos, ej: 1 hora
    }
}

# Django-Redis CACHE Session
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"

# Name of cache backend to cache user agents. If it not specified default
# cache alias will be used. Set to `None` to disable caching.
USER_AGENTS_CACHE = 'default'
