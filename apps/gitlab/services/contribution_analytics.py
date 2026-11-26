"""Transparent, date-bounded comparison queries for normalized GitLab commits.

These metrics describe observed repository activity, not individual productivity.
Unresolved author identities are reported separately and never guessed by name.
"""
from django.db.models import Count, Q, Sum

from apps.gitlab.models import GitLabCommitRecord, Team


def _commit_queryset(*, since, until, project_id=None):
    queryset = GitLabCommitRecord.objects.filter(
        authored_at__isnull=False,
        authored_at__gte=since,
        authored_at__lt=until,
    )
    if project_id is not None:
        queryset = queryset.filter(project__gitlab_project_id=str(project_id))
    return queryset


def compare_contributors(*, since, until, project_id=None, limit=100):
    """Return resolved contributors plus an explicit unresolved-identity count."""
    commits = _commit_queryset(since=since, until=until, project_id=project_id)
    resolved = (
        commits.filter(gitlab_user__isnull=False)
        .values("gitlab_user_id", "gitlab_user__username", "gitlab_user__name")
        .annotate(
            commit_count=Count("id"),
            project_count=Count("project_id", distinct=True),
            additions=Sum("additions"),
            deletions=Sum("deletions"),
        )
        .order_by("-commit_count", "gitlab_user__username")[:limit]
    )
    return {
        "contributors": list(resolved),
        "unresolved_commit_count": commits.filter(gitlab_user__isnull=True).count(),
        "total_commit_count": commits.count(),
    }


def compare_teams(*, since, until, department_id=None, project_id=None, limit=100):
    """Compare commits by explicit active TeamMember assignments.

    A commit is attributed to every active team to which its resolved author is
    assigned. Projects assigned to a team do not, by themselves, imply authorship.
    """
    commits = _commit_queryset(since=since, until=until, project_id=project_id)
    teams = Team.objects.filter(is_active=True)
    if department_id is not None:
        teams = teams.filter(department_id=department_id)

    rows = (
        teams.values("id", "name", "department__name")
        .annotate(
            commit_count=Count(
                "members__gitlab_user__contribution_commits",
                filter=Q(members__is_active=True, members__gitlab_user__contribution_commits__in=commits),
                distinct=True,
            ),
            contributor_count=Count(
                "members__gitlab_user_id",
                filter=Q(members__is_active=True, members__gitlab_user__contribution_commits__in=commits),
                distinct=True,
            ),
            project_count=Count(
                "members__gitlab_user__contribution_commits__project_id",
                filter=Q(members__is_active=True, members__gitlab_user__contribution_commits__in=commits),
                distinct=True,
            ),
            additions=Sum(
                "members__gitlab_user__contribution_commits__additions",
                filter=Q(members__is_active=True, members__gitlab_user__contribution_commits__in=commits),
            ),
            deletions=Sum(
                "members__gitlab_user__contribution_commits__deletions",
                filter=Q(members__is_active=True, members__gitlab_user__contribution_commits__in=commits),
            ),
        )
        .order_by("-commit_count", "department__name", "name")[:limit]
    )
    return {
        "teams": list(rows),
        "unresolved_commit_count": commits.filter(gitlab_user__isnull=True).count(),
        "total_commit_count": commits.count(),
    }



def contribution_timeline(*, since, until, interval="week", project_id=None):
    """Aggregate observed contribution volume by calendar week or month."""
    from django.db.models.functions import TruncMonth, TruncWeek

    truncation = {"week": TruncWeek, "month": TruncMonth}.get(interval)
    if truncation is None:
        raise ValueError("interval must be 'week' or 'month'")

    commits = _commit_queryset(since=since, until=until, project_id=project_id)
    rows = (
        commits.annotate(period=truncation("authored_at"))
        .values("period")
        .annotate(
            commit_count=Count("id"),
            contributor_count=Count("gitlab_user_id", distinct=True),
            project_count=Count("project_id", distinct=True),
            additions=Sum("additions"),
            deletions=Sum("deletions"),
            unresolved_commit_count=Count("id", filter=Q(gitlab_user__isnull=True)),
        )
        .order_by("period")
    )
    return list(rows)
