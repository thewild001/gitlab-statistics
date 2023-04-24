from .settings import *


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', default='p)nuo5jcpu@e+!zvexzg9#dji5*4m@r=_h(r7xilnx=kqrecr6')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

CSRF_TRUSTED_ORIGINS = ['https://gitlab-tools.up.railway.app']


MIDDLEWARE = ['django.middleware.cache.UpdateCacheMiddleware'] + MIDDLEWARE + ['django.middleware.cache.FetchFromCacheMiddleware']



DATABASES = {
     'default': dj_database_url.config(
        # Feel free to alter this value to suit your needs.
        default='postgresql://postgres:ffKIEEYqk7tqbfdWTWtr@containers-us-west-17.railway.app:6424/railway',
        conn_max_age=600
    )
}



# Django-Redis CACHE
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://default:OwxYZC8pd3A4evTKy0rb@containers-us-west-166.railway.app:5687",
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



