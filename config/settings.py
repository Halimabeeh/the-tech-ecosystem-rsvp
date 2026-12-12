from pathlib import Path
import environ

BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env(DEBUG=(bool, False), EMAIL_USE_TLS=(bool, True))
if (BASE_DIR / ".env").exists():
    environ.Env.read_env(BASE_DIR / ".env")
SECRET_KEY = env("SECRET_KEY", default="dev-only-change-me")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "events",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware", "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {"default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
# Keep the Neon database name explicit if a provider URL omits its path.
if DATABASES["default"]["ENGINE"].endswith("postgresql") and not DATABASES["default"].get("NAME"):
    DATABASES["default"]["NAME"] = env("DB_NAME", default="neondb")
if DATABASES["default"]["ENGINE"].endswith("postgresql") and env("DB_HOSTADDR", default=""):
    DATABASES["default"].setdefault("OPTIONS", {})["hostaddr"] = env("DB_HOSTADDR")
AUTH_PASSWORD_VALIDATORS = [
    {"NAME":"django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME":"django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME":"django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
_media_root = env("MEDIA_ROOT", default="")
MEDIA_ROOT = Path(_media_root) if _media_root else BASE_DIR / "media"
_cloudinary_name = env("CLOUDINARY_CLOUD_NAME", default="")
_cloudinary_key = env("CLOUDINARY_API_KEY", default="")
_cloudinary_secret = env("CLOUDINARY_API_SECRET", default="")
_cloudinary_configured = bool(_cloudinary_name and _cloudinary_key and _cloudinary_secret)
MEDIA_STORAGE_CONFIGURED = DEBUG or bool(_media_root) or _cloudinary_configured
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
if _cloudinary_configured:
    INSTALLED_APPS += ["cloudinary", "cloudinary_storage"]
    CLOUDINARY_STORAGE = {
        "CLOUD_NAME": _cloudinary_name,
        "API_KEY": _cloudinary_key,
        "API_SECRET": _cloudinary_secret,
        "SECURE": True,
        "PREFIX": "tech-ecosystem",
        "MEDIA_TAG": "tech-ecosystem-speakers",
    }
    STORAGES["default"] = {
        "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage"
    }
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
GMAIL_BRIDGE_URL = env("GMAIL_BRIDGE_URL", default="")
GMAIL_BRIDGE_TOKEN = env("GMAIL_BRIDGE_TOKEN", default="")
if GMAIL_BRIDGE_URL and GMAIL_BRIDGE_TOKEN:
    EMAIL_BACKEND = "events.email_backend.GmailAppsScriptBackend"
elif env("EMAIL_HOST", default=""):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env("EMAIL_USE_TLS")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="The Tech Ecosystem <tutabornoma@gmail.com>")
SITE_URL = env("SITE_URL", default="http://127.0.0.1:8000")
ORGANIZER_EMAIL = env("ORGANIZER_EMAIL", default="tutabornoma@gmail.com")
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
