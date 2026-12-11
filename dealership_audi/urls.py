from django.contrib import admin
from django.urls import path, include 

from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

from .health import health

urlpatterns = [
    path("health/", health, name="health"),
    path("", RedirectView.as_view(pattern_name="magazin_audi:index")),
    path('admin/', admin.site.urls),
    path('magazin_audi/', include("magazin_audi.urls")),
]

if settings.DEBUG and not settings.CATALOG_STORAGE_URL:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.CATALOG_STORAGE_URL:
    from magazin_audi.blob_images import category_image
    urlpatterns.append(path("catalog-media/categorii/<str:filename>", category_image))
