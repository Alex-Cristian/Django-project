import logging
from functools import lru_cache

from azure.core.exceptions import AzureError, ResourceNotFoundError
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import ContainerClient
from django.conf import settings
from django.http import Http404, HttpResponse
from django.views.decorators.http import require_safe

logger = logging.getLogger(__name__)
CATEGORY_IMAGES = {"hatchback.jpg", "sedan.jpg", "suv.jpg"}


@lru_cache(maxsize=1)
def category_container():
    return ContainerClient(
        account_url=settings.CATALOG_STORAGE_URL,
        container_name="categorii",
        credential=ManagedIdentityCredential(),
        retry_total=1,
        connection_timeout=5,
        read_timeout=10,
    )


@require_safe
def category_image(request, filename):
    if filename not in CATEGORY_IMAGES:
        raise Http404
    try:
        blob = category_container().download_blob(filename)
        image = blob.readall()
    except ResourceNotFoundError:
        raise Http404 from None
    except AzureError as error:
        logger.warning("Cannot load category image %s (%s)", filename, type(error).__name__)
        return HttpResponse(status=503, headers={"Retry-After": "30", "Cache-Control": "no-store"})

    return HttpResponse(image, content_type="image/jpeg", headers={
        "Cache-Control": "public, max-age=300",
        "ETag": blob.properties.etag,
    })
