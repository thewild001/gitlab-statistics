from .settings import *


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', default='p)nuo5jcpu@e+!zvexzg9#dji5*4m@r=_h(r7xilnx=kqrecr6')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = 'RENDER' not in os.environ

# FORCE TEMPORAL
DEBUG = True

RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)


MIDDLEWARE = ['django.middleware.cache.UpdateCacheMiddleware'] + MIDDLEWARE + ['django.middleware.cache.FetchFromCacheMiddleware']

if 'RENDER' in os.environ:
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')


DATABASES = {
     'default': dj_database_url.config(
        # Feel free to alter this value to suit your needs.
        default='postgres://pguser:lX2itoqiCBQpvUXws8lRBz12NHRnOLKu@dpg-cgubptaut4mcfrhnvce0-a/db_j7hq',
        conn_max_age=600
    )
}



# Django-Redis CACHE
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://red-cgubtvl269vbmeq9ctfg:6379",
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


# This setting tells Django at which URL static files are going to be served to the user.
# Here, they well be accessible at your-domain.onrender.com/static/...
STATIC_URL = '/static/'

# Following settings only make sense on production and may break development environments.
if not DEBUG:
    # Tell Django to copy statics to the `staticfiles` directory
    # in your application directory on Render.
    STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

    if not os.path.isdir(STATIC_ROOT):
        os.makedirs(STATIC_ROOT, mode=0o755)

    # Turn on WhiteNoise storage backend that takes care of compressing static files
    # and creating unique names for each version so they can safely be cached forever.
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
    WHITENOISE_JS_COMPRESSOR = None
    COMPRESS_ENABLED=False
    STATICFILES_EXCLUDED_DIRS=['assets/']
