from .settings import *


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY') or os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise ImproperlyConfigured('DJANGO_SECRET_KEY must be configured in production.')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)


MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")


DATABASES = {
     'default': dj_database_url.config(
        # Feel free to alter this value to suit your needs.
        default=os.environ['DATABASE_URL'],
        conn_max_age=600
    )
}



# Django-Redis CACHE
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ["REDIS_URL"],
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
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }
    WHITENOISE_JS_COMPRESSOR = None
    COMPRESS_ENABLED=False
    STATICFILES_EXCLUDED_DIRS=['assets/']


# Explicit host/origin allowlists for production deployments.
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]


# Celery uses the same private Redis service as the Django cache by default.
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", os.environ["REDIS_URL"])
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", os.environ["REDIS_URL"])
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60


# Production browser security. Enable secure cookies when serving the app over HTTPS.
SECURE_COOKIES = os.environ.get("SECURE_COOKIES", "False").lower() in ("1", "true", "yes")
SESSION_COOKIE_SECURE = SECURE_COOKIES
CSRF_COOKIE_SECURE = SECURE_COOKIES
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "False").lower() in ("1", "true", "yes")
if os.environ.get("TRUST_PROXY_SSL_HEADER", "False").lower() in ("1", "true", "yes"):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = max(0, int(os.environ.get("SECURE_HSTS_SECONDS", "0")))
SECURE_HSTS_INCLUDE_SUBDOMAINS = (
    os.environ.get("SECURE_HSTS_INCLUDE_SUBDOMAINS", "False").lower()
    in ("1", "true", "yes")
)
SECURE_HSTS_PRELOAD = (
    os.environ.get("SECURE_HSTS_PRELOAD", "False").lower() in ("1", "true", "yes")
)
