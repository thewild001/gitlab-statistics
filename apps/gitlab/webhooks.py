import hmac
import json
import logging

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.gitlab.models import GitLabWebhookEvent
from apps.gitlab.tasks import process_gitlab_webhook_event

logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def gitlab_webhook(request):
    expected = getattr(settings, "GITLAB_WEBHOOK_TOKEN", "")
    supplied = request.headers.get("X-Gitlab-Token", "")
    if not expected or not hmac.compare_digest(expected, supplied):
        return JsonResponse({"detail": "Invalid webhook token"}, status=403)

    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"detail": "Invalid JSON payload"}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({"detail": "Expected a JSON object"}, status=400)

    event_uuid = request.headers.get("X-Gitlab-Event-UUID") or None
    event_type = request.headers.get("X-Gitlab-Event", "unknown")
    project = payload.get("project") or {}
    user = payload.get("user") or {}
    event, created = GitLabWebhookEvent.objects.get_or_create(
        event_uuid=event_uuid,
        defaults={
            "event_type": event_type,
            "project_id": project.get("id"),
            "author_id": user.get("id"),
            "payload": payload,
        },
    ) if event_uuid else (
        GitLabWebhookEvent.objects.create(
            event_type=event_type,
            project_id=project.get("id"),
            author_id=user.get("id"),
            payload=payload,
        ),
        True,
    )

    if created or (event.processed_at is None and event.processing_error):
        try:
            process_gitlab_webhook_event.delay(str(event.pk))
            if event.processing_error:
                event.processing_error = ""
                event.save(update_fields=("processing_error",))
        except Exception as exc:
            logger.exception("Could not enqueue GitLab webhook event %s", event.pk)
            event.processing_error = f"Queueing failed: {exc}"[:4000]
            event.save(update_fields=("processing_error",))
            return JsonResponse(
                {"detail": "Event stored but could not be queued", "event_id": str(event.pk)},
                status=202,
            )

    return JsonResponse(
        {"accepted": True, "duplicate": not created, "event_id": str(event.pk)},
        status=202,
    )
