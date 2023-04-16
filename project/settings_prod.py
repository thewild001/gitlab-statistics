from .settings import *

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'v(2$_h=#t2i8mwnrvdu94_f4w4)+5$h&2-3*&)f#es#o(8*kbh'

SENTRY_ENVIRONMENT = 'production'

import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="http://9db10caefa88471a80a32fb06ccd98c1@localhost:9000/2",
    integrations=[DjangoIntegration()],
    environment=SENTRY_ENVIRONMENT
)


# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

MIDDLEWARE = ['django.middleware.cache.UpdateCacheMiddleware'] + MIDDLEWARE + ['django.middleware.cache.FetchFromCacheMiddleware']

CONN_MAX_AGE = 10

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'arch_test',
        'USER': 'postgres',
        'PASSWORD': 'postgres',
        'HOST': 'localhost',
        'PORT': '',
    },
    'kinder': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'studentsDB.sqlite3'),
    }
}


# Django-Redis CACHE
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
        #"LOCATION": 'unix://var/run/redis/redis.sock',
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            'TIMEOUT': 3600, # segundos, ej: 1 hora
            #"IGNORE_EXCEPTIONS": True,
        },
        #"KEY_PREFIX": "ak"
    }
}

# Django-Redis CACHE Session
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"

# Name of cache backend to cache user agents. If it not specified default
# cache alias will be used. Set to `None` to disable caching.
USER_AGENTS_CACHE = 'default'

SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'] = timedelta(days=2)
SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'] = timedelta(days=5)
