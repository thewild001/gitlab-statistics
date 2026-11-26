from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.core.paginator import Paginator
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
    search = request.GET.get("q", "").strip()
    state = request.GET.get("state", "").strip()
    queryset = GitLabUserRecord.objects.all()
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) | Q(username__icontains=search)
        )
    if state:
        queryset = queryset.filter(state=state)
    total_users = queryset.count()
    users = Paginator(
        queryset.annotate(
            membership_count=Count("memberships", distinct=True),
            assignment_count=Count("team_assignments", distinct=True),
        ).order_by("name", "username"),
        25,
    ).get_page(request.GET.get("page"))
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "users", "Usuarios", "Directorio de identidades sincronizadas desde GitLab.",
        request, users=users, total_users=total_users, search=search, selected_state=state,
        user_states=GitLabUserRecord.objects.order_by().values_list("state", flat=True).distinct(),
    ))


@login_required
def workspace_projects(request):
    search = request.GET.get("q", "").strip()
    queryset = GitlabProjectModel.objects.all()
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) | Q(gitlab_project_id__icontains=search)
        )
    total_projects = queryset.count()
    projects = Paginator(queryset.order_by("name"), 25).get_page(request.GET.get("page"))
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "projects", "Proyectos", "Inventario de proyectos registrados en el workspace.",
        request, projects=projects, total_projects=total_projects, search=search,
    ))


@login_required
def workspace_activity(request):
    search = request.GET.get("q", "").strip()
    event_type = request.GET.get("event_type", "").strip()
    queryset = GitLabWebhookEvent.objects.all()
    if search.isdigit():
        queryset = queryset.filter(
            Q(project_id=int(search)) | Q(author_id=int(search))
        )
    elif search:
        queryset = queryset.filter(event_type__icontains=search)
    if event_type:
        queryset = queryset.filter(event_type=event_type)
    total_events = queryset.count()
    events = Paginator(queryset.order_by("-received_at"), 50).get_page(request.GET.get("page"))
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "activity", "Actividad", "Eventos recibidos mediante la integración de GitLab.",
        request, events=events, total_events=total_events, search=search,
        selected_event_type=event_type,
        event_types=GitLabWebhookEvent.objects.order_by().values_list("event_type", flat=True).distinct(),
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
