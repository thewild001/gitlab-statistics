from celery import shared_task
from django.utils import timezone

from apps.gitlab.models import GitLabWebhookEvent
from apps.gitlab.services.synchronization import sync_group_tree
from apps.gitlab.services.commit_ingestion import sync_group_contributions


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
        result = sync_group_tree()
        # Push events reduce latency, but scheduled/API ingestion remains the
        # completeness mechanism and performs an idempotent overlap backfill.
        if event.event_type == "Push Hook" and event.project_id:
            from apps.gitlab.services.commit_ingestion import sync_group_contributions
            sync_group_contributions()
        event.processed_at = timezone.now()
        event.processing_error = ""
        event.save(update_fields=("processed_at", "processing_error"))
        return result
    except Exception as exc:
        event.processing_error = str(exc)[:4000]
        event.save(update_fields=("processing_error",))
        raise
