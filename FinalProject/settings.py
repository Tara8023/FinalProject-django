
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-1e6%%*8m3*b8t=)jt57e8&e8pvts#!jv=hwvr!vtd!icr!rcl5'
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost", ".ngrok-free.app", ".ngrok-free.dev"]


CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://*.ngrok-free.app",
    "https://*.ngrok-free.dev",
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "jalali_date",
]

AUTH_USER_MODEL = "core.CustomUser"

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "FinalProject.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "FinalProject.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "fa"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ----- اضافه‌شده برای دیپلوی روی Render (فقط افزوده؛ نه جایگزین) -----
# - تنظیم ENV ها (SECRET_KEY/DEBUG/Hosts/CSRF)
# - WhiteNoise برای سرو فایل‌های استاتیک در تولید
# - STATIC_ROOT برای collectstatic
# - پشتیبانی از DATABASE_URL (در صورت وجود Postgres)

# ⬇️ کتابخانه‌های لازم برای بخش اضافه‌شده
import os
from urllib.parse import urlparse
try:
    import dj_database_url
except ImportError:
    dj_database_url = None  # اگر محلی نصب نیست، مشکلی نیست؛ روی سرور نصب می‌شود.

# 1) اجازه بده در محیط تولید، مقادیر از ENV بیاد ولی پیش‌فرض‌ها همون‌های خودت بمونه
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", SECRET_KEY)
DEBUG = os.environ.get("DJANGO_DEBUG", "True" if DEBUG else "False") == "True"

# اگر آدرس سرویس Render رو به‌صورت ENV داری، به ALLOWED_HOSTS و CSRF اضافه کن
RENDER_EXTERNAL_URL = os.environ.get("RENDER_EXTERNAL_URL")
if RENDER_EXTERNAL_URL:
    _host = urlparse(RENDER_EXTERNAL_URL).netloc
    if _host and _host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_host)
    _origin = RENDER_EXTERNAL_URL.replace("http://", "https://")
    try:
        # اگر لیست موجوده، فقط اضافه کن
        if _origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(_origin)
    except NameError:
        # اگر قبلاً تعریف نشده بود
        CSRF_TRUSTED_ORIGINS = [_origin]

# 2) WhiteNoise را بدون تغییر به ترتیب اصلی، «در جای درست» درج کن
#    (بعد از SecurityMiddleware و قبل از SessionMiddleware)
if "whitenoise.middleware.WhiteNoiseMiddleware" not in MIDDLEWARE:
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

# 3) مسیر خروجی استاتیک برای collectstatic
STATIC_ROOT = BASE_DIR / "staticfiles"

# 4) استوریج بهینه برای تولید (فشرده + Manifest)
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# 5) هدری که پشت پروکسی HTTPS روی Render تنظیم می‌شود
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# 6) کوکی‌های امن در حالت تولید
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

# 7) اگر DATABASE_URL ست شد (مثلاً Postgres در Render)، از آن استفاده کن؛
#    در غیر این صورت همان sqlite خودت دست‌نخورده می‌ماند.
if dj_database_url:
    _db = dj_database_url.config(default=None, conn_max_age=600)
    if _db:
        DATABASES["default"] = _db

# استفاده از Postgres اگر DATABASE_URL وجود داشت
import os
try:
    import dj_database_url
    url = os.environ.get("DATABASE_URL")
    if url:
        DATABASES["default"] = dj_database_url.parse(
            url,
            conn_max_age=600,
            ssl_require=False,  # برای Internal URL
        )
except Exception:
    pass

JALALI_DATE_DEFAULTS = {
    'STRFTIME_FORMAT': '%Y/%m/%d',
    'PERSIAN_DIGITS': True,
}