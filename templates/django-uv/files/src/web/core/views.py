from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health(request: HttpRequest) -> JsonResponse:
    """Answers that the site is up; a load balancer's check."""
    return JsonResponse({"status": "ok"})
