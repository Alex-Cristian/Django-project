from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe


# git archive expands this placeholder to the commit that supplied the files.
ARCHIVED_COMMIT = "$Format:%H$"


@require_safe
@never_cache
def health(request):
    commit = None if ARCHIVED_COMMIT.startswith("$") else ARCHIVED_COMMIT
    return JsonResponse({"status": "ok", "commit": commit})
