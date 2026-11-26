from datetime import date
import logging

import gitlab
from django.conf import settings
from django.utils import timezone

from apps.gitlab.models import (
    GitLabGroupRecord,
    GitLabMembershipRecord,
    GitLabSyncState,
    GitLabUserRecord,
    GitlabProjectModel,
)

logger = logging.getLogger(__name__)


def _as_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def _client():
    if not settings.GITLAB_URL or not settings.GITLAB_TOKEN:
        raise RuntimeError("GITLAB_URL and GITLAB_TOKEN must be configured")
    client = gitlab.Gitlab(settings.GITLAB_URL, private_token=settings.GITLAB_TOKEN)
    client.auth()
    return client


def _upsert_user(member):
    user, _ = GitLabUserRecord.objects.update_or_create(
        external_id=int(member.id),
        defaults={
            "username": getattr(member, "username", "") or "",
            "name": getattr(member, "name", "") or "",
            "state": getattr(member, "state", "") or "",
            "avatar_url": getattr(member, "avatar_url", "") or "",
            "web_url": getattr(member, "web_url", "") or "",
            "last_activity_on": _as_date(getattr(member, "last_activity_on", None)),
            "last_synced_at": timezone.now(),
        },
    )
    return user


def _upsert_membership(member, *, group, scope, project_id=None):
    user = _upsert_user(member)
    GitLabMembershipRecord.objects.update_or_create(
        user=user,
        group=group,
        scope=scope,
        gitlab_project_id=project_id,
        defaults={
            "access_level": int(getattr(member, "access_level", 0) or 0),
            "state": getattr(member, "state", "active") or "active",
            "expires_at": _as_date(getattr(member, "expires_at", None)),
        },
    )
    return user


def sync_group_tree(group_id=None):
    """Synchronize a GitLab group, descendant groups, projects and memberships.

    GitLab remains the source of truth for external identities and access levels.
    Organizational departments and teams remain application-owned.
    """
    root_id = group_id or getattr(settings, "GITLAB_GROUP_ID", None)
    if not root_id:
        raise RuntimeError("Set GITLAB_GROUP_ID or pass a group_id")

    client = _client()
    summary = {
        "groups": 0,
        "users": 0,
        "memberships": 0,
        "projects": 0,
        "project_memberships": 0,
    }
    _sync_group(client, int(root_id), None, summary)
    return summary


def _sync_group(client, external_group_id, parent_record, summary):
    key = str(external_group_id)
    state, _ = GitLabSyncState.objects.get_or_create(
        resource_type="group", resource_key=key
    )
    state.status = GitLabSyncState.STATUS_RUNNING
    state.last_error = ""
    state.save(update_fields=("status", "last_error", "updated_at"))

    try:
        remote = client.groups.get(external_group_id)
        record, _ = GitLabGroupRecord.objects.update_or_create(
            external_id=int(remote.id),
            defaults={
                "name": remote.name,
                "full_path": remote.full_path,
                "web_url": getattr(remote, "web_url", "") or "",
                "parent": parent_record,
                "last_synced_at": timezone.now(),
            },
        )
        summary["groups"] += 1

        for member in remote.members.list(iterator=True):
            _upsert_membership(
                member,
                group=record,
                scope=GitLabMembershipRecord.SCOPE_GROUP,
            )
            summary["users"] += 1
            summary["memberships"] += 1

        for remote_project in remote.projects.list(
            iterator=True, include_subgroups=False
        ):
            project_id = int(remote_project.id)
            project_key = str(project_id)
            project_record = GitlabProjectModel.objects.filter(
                gitlab_project_id=project_key
            ).first()
            if project_record is None:
                GitlabProjectModel.objects.create(
                    gitlab_project_id=project_key,
                    name=getattr(remote_project, "name", project_key)[:100],
                    is_enabled=True,
                )
            else:
                project_record.name = getattr(remote_project, "name", project_key)[:100]
                project_record.is_enabled = True
                project_record.save(
                    update_fields=("name", "is_enabled", "update_date")
                )
            summary["projects"] += 1

            # Project memberships are needed to identify contributors who are
            # not direct members of the parent group.
            project = client.projects.get(project_id)
            for member in project.members.list(iterator=True):
                _upsert_membership(
                    member,
                    group=record,
                    scope=GitLabMembershipRecord.SCOPE_PROJECT,
                    project_id=project_id,
                )
                summary["users"] += 1
                summary["memberships"] += 1
                summary["project_memberships"] += 1

        state.status = GitLabSyncState.STATUS_SUCCESS
        state.last_synced_at = timezone.now()
        state.cursor = str(state.last_synced_at.isoformat())
        state.save(
            update_fields=("status", "last_synced_at", "cursor", "updated_at")
        )

        for child in remote.subgroups.list(iterator=True):
            _sync_group(client, int(child.id), record, summary)

    except Exception as exc:
        state.status = GitLabSyncState.STATUS_FAILED
        state.last_error = str(exc)[:4000]
        state.save(update_fields=("status", "last_error", "updated_at"))
        logger.exception("GitLab group synchronization failed for %s", key)
        raise
