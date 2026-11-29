"""Bounded, idempotent ingestion of GitLab commit metadata."""
import hashlib
import hmac
import logging
from datetime import timedelta

import gitlab
from django.conf import settings
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.gitlab.models import GitLabAuthorIdentityMapping, GitLabCommitRecord, GitLabSyncState, GitlabProjectModel

logger = logging.getLogger(__name__)
OVERLAP = timedelta(days=3)


def _client():
    if not settings.GITLAB_URL or not settings.GITLAB_TOKEN:
        raise RuntimeError("GITLAB_URL and GITLAB_TOKEN must be configured")
    client = gitlab.Gitlab(settings.GITLAB_URL, private_token=settings.GITLAB_TOKEN)
    client.auth()
    return client


def _datetime(value):
    if not value:
        return None
    parsed = parse_datetime(str(value))
    if parsed and timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


def _email_fingerprint(value):
    normalized = (value or "").strip().casefold()
    if not normalized:
        return ""
    return hmac.new(
        str(getattr(settings, "GITLAB_AUTHOR_HASH_KEY", "") or settings.SECRET_KEY).encode(), normalized.encode(), hashlib.sha256
    ).hexdigest()


def _remote_project_ids(client, group_id):
    group = client.groups.get(int(group_id))
    for project in group.projects.list(iterator=True, include_subgroups=True):
        yield int(project.id)


def _sync_project_commits(client, project_id, *, backfill_days):
    project_record = GitlabProjectModel.objects.filter(
        gitlab_project_id=str(project_id)
    ).first()
    if project_record is None:
        logger.warning("Skipping GitLab project %s: local project record missing", project_id)
        return 0

    state, _ = GitLabSyncState.objects.get_or_create(
        resource_type="commits", resource_key=str(project_id)
    )
    now = timezone.now()
    if state.cursor:
        cursor = _datetime(state.cursor)
        since = (cursor or now - timedelta(days=backfill_days)) - OVERLAP
    else:
        since = now - timedelta(days=backfill_days)

    state.status = GitLabSyncState.STATUS_RUNNING
    state.last_error = ""
    state.save(update_fields=("status", "last_error", "updated_at"))
    count = 0
    newest = cursor if state.cursor else None
    try:
        remote_project = client.projects.get(project_id)
        for item in remote_project.commits.list(
            iterator=True, since=since.isoformat(), with_stats=True
        ):
            authored_at = _datetime(getattr(item, "authored_date", None))
            committed_at = _datetime(getattr(item, "committed_date", None))
            author_email = getattr(item, "author_email", "") or ""
            fingerprint = _email_fingerprint(author_email)
            mapping = (
                GitLabAuthorIdentityMapping.objects.filter(
                    email_fingerprint=fingerprint, is_active=True
                ).select_related("gitlab_user").first()
                if fingerprint else None
            )
            stats = getattr(item, "stats", None) or {}
            if not stats and hasattr(item, "attributes"):
                stats = item.attributes.get("stats") or {}
            GitLabCommitRecord.objects.update_or_create(
                project=project_record,
                sha=str(item.id),
                defaults={
                    "gitlab_user": mapping.gitlab_user if mapping else None,
                    "author_name": (getattr(item, "author_name", "") or "")[:255],
                    "author_email_hash": fingerprint,
                    "authored_at": authored_at,
                    "committed_at": committed_at,
                    "additions": stats.get("additions"),
                    "deletions": stats.get("deletions"),
                    "total_changes": stats.get("total"),
                    "web_url": (getattr(item, "web_url", "") or "")[:1024],
                },
            )
            count += 1
            candidate = committed_at or authored_at
            if candidate and (newest is None or candidate > newest):
                newest = candidate

        state.cursor = newest.isoformat() if newest else now.isoformat()
        state.last_synced_at = now
        state.status = GitLabSyncState.STATUS_SUCCESS
        state.save(update_fields=("cursor", "last_synced_at", "status", "updated_at"))
        return count
    except Exception as exc:
        state.status = GitLabSyncState.STATUS_FAILED
        state.last_error = str(exc)[:4000]
        state.save(update_fields=("status", "last_error", "updated_at"))
        raise



def sync_project_contributions(project_id):
    """Refresh one project after a Push Hook without scanning the whole group."""
    client = _client()
    backfill_days = max(1, int(getattr(settings, "GITLAB_CONTRIBUTION_BACKFILL_DAYS", 90)))
    return _sync_project_commits(client, int(project_id), backfill_days=backfill_days)


def sync_group_contributions(group_id=None):
    root_id = group_id or getattr(settings, "GITLAB_GROUP_ID", None)
    if not root_id:
        raise RuntimeError("Set GITLAB_GROUP_ID or pass a group_id")
    client = _client()
    backfill_days = max(1, int(getattr(settings, "GITLAB_CONTRIBUTION_BACKFILL_DAYS", 90)))
    summary = {"projects": 0, "commits": 0}
    for project_id in _remote_project_ids(client, root_id):
        summary["commits"] += _sync_project_commits(
            client, project_id, backfill_days=backfill_days
        )
        summary["projects"] += 1
    return summary



def apply_author_identity_mappings():
    """Reconcile previously ingested commits against staff-verified mappings."""
    updated = 0
    mappings = GitLabAuthorIdentityMapping.objects.filter(is_active=True).select_related("gitlab_user")
    for mapping in mappings.iterator():
        updated += GitLabCommitRecord.objects.filter(
            author_email_hash=mapping.email_fingerprint
        ).exclude(gitlab_user=mapping.gitlab_user).update(
            gitlab_user=mapping.gitlab_user
        )
    return updated
