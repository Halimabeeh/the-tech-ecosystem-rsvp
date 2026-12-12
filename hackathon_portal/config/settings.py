from pathlib import Path
import environ
from urllib.parse import urlparse
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
env = environ.Env(DEBUG=(bool, False), EMAIL_USE_TLS=(bool, True))
if (BASE_DIR / ".env").exists():
    environ.Env.read_env(BASE_DIR / ".env")
DEBUG = env("DEBUG")
SECRET_KEY = env("SECRET_KEY", default="")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "local-preview-only-change-before-deploy"
    else:
        raise ImproperlyConfigured("Set a unique SECRET_KEY for the Hackathon service.")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "applications",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
              "OPTIONS": {"context_processors": ["django.template.context_processors.request", "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages", "applications.context_processors.hackathon_admin_dashboard"]}}]
WSGI_APPLICATION = "config.wsgi.application"
DATABASE_URL = env("DATABASE_URL", default="")
if not DATABASE_URL and not DEBUG:
    raise ImproperlyConfigured("Set DATABASE_URL to the shared PostgreSQL database before deploying.")
DATABASES = {"default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True
# Keep static asset URLs rooted so admin pages load styles from /admin/ routes.
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
PROPOSAL_BUCKET = env("PROPOSAL_BUCKET", default="")
PROPOSAL_ACCESS_KEY = env("PROPOSAL_ACCESS_KEY", default="")
PROPOSAL_SECRET_KEY = env("PROPOSAL_SECRET_KEY", default="")
PROPOSAL_ENDPOINT_URL = env("PROPOSAL_ENDPOINT_URL", default="")
_cloudinary_name = env("CLOUDINARY_CLOUD_NAME", default="")
_cloudinary_key = env("CLOUDINARY_API_KEY", default="")
_cloudinary_secret = env("CLOUDINARY_API_SECRET", default="")
_cloudinary_configured = bool(_cloudinary_name and _cloudinary_key and _cloudinary_secret)
_s3_proposals_configured = bool(PROPOSAL_BUCKET and PROPOSAL_ACCESS_KEY and PROPOSAL_SECRET_KEY and PROPOSAL_ENDPOINT_URL)
PROPOSAL_STORAGE_CONFIGURED = _cloudinary_configured or _s3_proposals_configured
if _cloudinary_configured:
    import cloudinary
    cloudinary.config(
        cloud_name=_cloudinary_name,
        api_key=_cloudinary_key,
        api_secret=_cloudinary_secret,
        secure=True,
    )
    STORAGES["default"] = {
        "BACKEND": "applications.storage.CloudinaryPrivateProposalStorage",
    }
elif _s3_proposals_configured:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": PROPOSAL_BUCKET,
            "region_name": env("PROPOSAL_REGION", default="auto"),
            "endpoint_url": PROPOSAL_ENDPOINT_URL,
            "access_key": PROPOSAL_ACCESS_KEY,
            "secret_key": PROPOSAL_SECRET_KEY,
            "default_acl": None,
            "querystring_auth": True,
            "file_overwrite": False,
        },
    }
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
GMAIL_BRIDGE_URL = env("GMAIL_BRIDGE_URL", default="")
GMAIL_BRIDGE_TOKEN = env("GMAIL_BRIDGE_TOKEN", default="")
EMAIL_NOTIFICATIONS_CONFIGURED = bool(GMAIL_BRIDGE_URL and GMAIL_BRIDGE_TOKEN)
if EMAIL_NOTIFICATIONS_CONFIGURED:
    EMAIL_BACKEND = "applications.email_backend.GmailAppsScriptBackend"
elif DEBUG:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
else:
    raise ImproperlyConfigured("Set GMAIL_BRIDGE_URL and GMAIL_BRIDGE_TOKEN so applicants receive email updates.")
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="The Hackathon · MIHub <tutabornoma@gmail.com>")
ORGANIZER_EMAIL = env("ORGANIZER_EMAIL", default="tutabornoma@gmail.com")
SITE_URL = env("SITE_URL", default="http://127.0.0.1:8000")
if not DEBUG:
    if not SITE_URL.startswith("https://") or not urlparse(SITE_URL).hostname:
        raise ImproperlyConfigured("Set SITE_URL to the public HTTPS URL for the Hackathon portal.")
    if not any(host not in {"localhost", "127.0.0.1"} for host in ALLOWED_HOSTS):
        raise ImproperlyConfigured("Set ALLOWED_HOSTS to include the Hackathon Railway domain.")
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
LOCAL_PREVIEW_MODE = env.bool("LOCAL_PREVIEW_MODE", default=False)
