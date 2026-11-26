from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from apps.gitlab.models import (
    Department, GitLabGroupRecord, GitLabMembershipRecord,
    GitLabSyncState, GitLabUserRecord, GitLabWebhookEvent,
    GitlabProjectModel, Team,
)


def _workspace_context(active, title, description, request, **extra):
    group = GitLabGroupRecord.objects.order_by("full_path").first()
    context = {
        "active_view": active,
        "page_title": title,
        "page_description": description,
        "gitlab_group": group,
        "navigation": [
            ("dashboard", "Dashboard", "gitlab:gitlab_index", "th-large"),
            ("users", "Usuarios", "gitlab:workspace_users", "users"),
            ("projects", "Proyectos", "gitlab:workspace_projects", "folder-open"),
            ("activity", "Actividad", "gitlab:workspace_activity", "chart-line"),
            ("assignments", "Asignaciones", "gitlab:workspace_assignments", "tasks"),
            ("alerts", "Alertas", "gitlab:workspace_alerts", "bell"),
            ("reports", "Informes", "gitlab:workspace_reports", "chart-bar"),
            ("settings", "Configuración", "gitlab:workspace_settings", "cog"),
        ],
    }
    context.update(extra)
    return context


@login_required
def workspace_users(request):
    users = GitLabUserRecord.objects.annotate(
        membership_count=Count("memberships", distinct=True),
        assignment_count=Count("team_assignments", distinct=True),
    ).order_by("name", "username")
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "users", "Usuarios", "Directorio de identidades sincronizadas desde GitLab.",
        request, users=users, total_users=users.count(),
    ))


@login_required
def workspace_projects(request):
    projects = GitlabProjectModel.objects.all().order_by("name")
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "projects", "Proyectos", "Inventario de proyectos registrados en el workspace.",
        request, projects=projects, total_projects=projects.count(),
    ))


@login_required
def workspace_activity(request):
    events = GitLabWebhookEvent.objects.order_by("-received_at")[:100]
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "activity", "Actividad", "Eventos recibidos mediante la integración de GitLab.",
        request, events=events, total_events=GitLabWebhookEvent.objects.count(),
    ))


@login_required
def workspace_assignments(request):
    departments = Department.objects.filter(is_active=True).prefetch_related(
        "teams__members__gitlab_user"
    )
    unassigned_users = GitLabUserRecord.objects.filter(team_assignments__isnull=True).distinct()
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "assignments", "Asignaciones", "Organización local de departamentos, equipos y miembros.",
        request, departments=departments, unassigned_users=unassigned_users,
        total_departments=departments.count(), total_teams=Team.objects.filter(is_active=True).count(),
    ))


@login_required
def workspace_alerts(request):
    failed_events = GitLabWebhookEvent.objects.exclude(processing_error="").order_by("-received_at")[:50]
    failed_syncs = GitLabSyncState.objects.filter(status=GitLabSyncState.STATUS_FAILED).order_by("-updated_at")
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "alerts", "Alertas", "Fallos de procesamiento y sincronización que requieren revisión.",
        request, failed_events=failed_events, failed_syncs=failed_syncs,
        failed_event_count=GitLabWebhookEvent.objects.exclude(processing_error="").count(),
        failed_sync_count=failed_syncs.count(),
    ))


@login_required
def workspace_reports(request):
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "reports", "Informes", "Resumen de los datos disponibles en la plataforma.",
        request,
        total_users=GitLabUserRecord.objects.count(),
        total_projects=GitlabProjectModel.objects.count(),
        total_memberships=GitLabMembershipRecord.objects.count(),
        total_events=GitLabWebhookEvent.objects.count(),
    ))


@login_required
def workspace_settings(request):
    latest_sync = GitLabSyncState.objects.order_by("-updated_at").first()
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "settings", "Configuración", "Estado de la integración y parámetros del workspace.",
        request,
        gitlab_url_configured=bool(getattr(settings, "GITLAB_URL", "")),
        gitlab_token_configured=bool(getattr(settings, "GITLAB_TOKEN", "")),
        group_configured=bool(getattr(settings, "GITLAB_GROUP_ID", "")),
        webhook_configured=bool(getattr(settings, "GITLAB_WEBHOOK_TOKEN", "")),
        latest_sync=latest_sync,
        sync_interval=getattr(settings, "GITLAB_SYNC_INTERVAL_SECONDS", 300),
        current_time=timezone.now(),
    ))
