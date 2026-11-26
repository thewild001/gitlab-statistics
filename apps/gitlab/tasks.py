from celery import shared_task
from django.utils import timezone

from apps.gitlab.models import GitLabWebhookEvent
from apps.gitlab.services.synchronization import sync_group_tree
from apps.gitlab.services.commit_ingestion import sync_group_contributions, sync_project_contributions


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def sync_gitlab_group(self, group_id=None):
    return sync_group_tree(group_id=group_id)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def sync_gitlab_contributions(self, group_id=None):
    return sync_group_contributions(group_id=group_id)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def process_gitlab_webhook_event(self, event_id):
    event = GitLabWebhookEvent.objects.get(pk=event_id)
    try:
        if event.event_type == "Push Hook" and event.project_id:
            # Push hooks only refresh the affected project's commit window.
            # The scheduled group ingestion remains the completeness fallback.
            result = {
                "project_id": event.project_id,
                "commits": sync_project_contributions(event.project_id),
            }
        else:
            result = sync_group_tree()

        event.processed_at = timezone.now()
        event.processing_error = ""
        event.save(update_fields=("processed_at", "processing_error"))
        return result
    except Exception as exc:
        event.processing_error = str(exc)[:4000]
        event.save(update_fields=("processing_error",))
        raise
