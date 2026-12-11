from django.urls import include, path
from django.views.generic import RedirectView

from .health import health

urlpatterns = [
    path("health/", health, name="health"),
    path("", RedirectView.as_view(pattern_name="magazin_audi:index")),
    path("magazin_audi/", include("magazin_audi.demo_urls")),
]

from django.conf import settings

if settings.CATALOG_STORAGE_URL:
    from magazin_audi.blob_images import category_image
    urlpatterns.append(path("catalog-media/categorii/<str:filename>", category_image))
