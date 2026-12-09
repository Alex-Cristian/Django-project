"""Read-only public catalogue for the Azure App Service F1 demo."""
from .settings import *

DEBUG = False
ROOT_URLCONF = "dealership_audi.demo_urls"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", *ALLOWED_HOSTS]
DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": (BASE_DIR / "demo" / "catalog.sqlite3").as_uri() + "?mode=ro&immutable=1",
    "OPTIONS": {"uri": True},
}}
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
SESSION_COOKIE_NAME = "showroom_demo"

if not CATALOG_STORAGE_URL:
    STATICFILES_DIRS = [("catalog-media", BASE_DIR / "demo" / "media")]
    MEDIA_URL = "/static/catalog-media/"
