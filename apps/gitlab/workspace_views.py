from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from django.utils.text import slugify
from uuid import uuid4
from datetime import datetime, time, timedelta
from django.db import transaction
from django.db.models import Count, Q, Prefetch
from django.core.paginator import Paginator
from django.shortcuts import render
from django.utils import timezone

from apps.gitlab.models import (
    Department, GitLabGroupRecord, GitLabMembershipRecord,
    GitLabSyncState, GitLabUserRecord, GitLabWebhookEvent,
    GitlabProjectModel, Team, TeamMember, OrganizationAuditLog, ProjectTeamAssignment,
)
from apps.gitlab.workspace_forms import DepartmentWorkspaceForm, TeamWorkspaceForm, TeamMemberWorkspaceForm, ProjectTeamAssignmentForm
from apps.gitlab.services.contribution_analytics import compare_contributors, compare_teams, contribution_timeline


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
    active_teams = Team.objects.filter(is_active=True).annotate(
        active_member_count=Count("members", filter=Q(members__is_active=True))
    ).prefetch_related("members__gitlab_user")
    departments = Department.objects.filter(is_active=True).prefetch_related(
        Prefetch("teams", queryset=active_teams)
    )
    unassigned_users = GitLabUserRecord.objects.exclude(
        team_assignments__is_active=True
    ).distinct()
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "assignments", "Asignaciones", "Organización local de departamentos, equipos y miembros.",
        request, departments=departments, unassigned_users=unassigned_users,
        total_departments=departments.count(),
        total_teams=Team.objects.filter(is_active=True).count(),
        audit_entries=OrganizationAuditLog.objects.select_related("actor")[:30],
        project_assignment_form=ProjectTeamAssignmentForm(),
        project_assignments=ProjectTeamAssignment.objects.filter(is_active=True).select_related("project", "team", "team__department")[:100],
        department_form=DepartmentWorkspaceForm(),
        team_form=TeamWorkspaceForm(),
        member_form=TeamMemberWorkspaceForm(),
    ))


def _record_organization_action(request, action, entity_type, entity, changes=None):
    OrganizationAuditLog.objects.create(
        actor=request.user, action=action, entity_type=entity_type,
        entity_id=entity.pk, entity_label=str(entity)[:255], changes=changes or {},
    )


def _staff_only(user):
    return user.is_authenticated and user.is_staff


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_create_department(request):
    form = DepartmentWorkspaceForm(request.POST)
    if form.is_valid():
        department = form.save(commit=False)
        department.slug = f"{slugify(department.name)[:130]}-{uuid4().hex[:6]}"
        department.save()
        _record_organization_action(request, OrganizationAuditLog.ACTION_CREATE, "department", department, {"name": department.name, "slug": department.slug})
        messages.success(request, "Departamento creado correctamente.")
    else:
        messages.error(request, "No se pudo crear el departamento. Revisa los campos.")
    return redirect("gitlab:workspace_assignments")


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_create_team(request):
    form = TeamWorkspaceForm(request.POST)
    if form.is_valid():
        team = form.save(commit=False)
        team.slug = f"{slugify(team.name)[:130]}-{uuid4().hex[:6]}"
        team.save()
        _record_organization_action(request, OrganizationAuditLog.ACTION_CREATE, "team", team, {"department_id": str(team.department_id), "name": team.name, "slug": team.slug, "lead_id": str(team.lead_id) if team.lead_id else None})
        messages.success(request, "Equipo creado correctamente.")
    else:
        messages.error(request, "No se pudo crear el equipo. Revisa los campos.")
    return redirect("gitlab:workspace_assignments")


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_assign_member(request):
    form = TeamMemberWorkspaceForm(request.POST)
    if form.is_valid():
        team = form.cleaned_data["team"]
        gitlab_user = form.cleaned_data["gitlab_user"]
        assignment = TeamMember.objects.filter(team=team, gitlab_user=gitlab_user).first()
        previous = {"is_active": assignment.is_active, "role": assignment.role} if assignment else None
        created = assignment is None
        if created:
            assignment = TeamMember(team=team, gitlab_user=gitlab_user)
        assignment.role = form.cleaned_data["role"]
        assignment.is_active = True
        assignment.save()
        action = OrganizationAuditLog.ACTION_ASSIGN if created or not previous["is_active"] else OrganizationAuditLog.ACTION_UPDATE
        _record_organization_action(request, action, "team_member", assignment, {
            "team_id": str(team.pk), "gitlab_user_id": str(gitlab_user.pk),
            "before": previous, "after": {"is_active": True, "role": assignment.role},
        })
        messages.success(request, "Usuario asignado al equipo." if created else "Asignación reactivada o actualizada.")
    else:
        messages.error(request, "No se pudo asignar el usuario. Puede que ya pertenezca al equipo.")
    return redirect("gitlab:workspace_assignments")


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_remove_member(request, assignment_id):
    assignment = TeamMember.objects.filter(pk=assignment_id, is_active=True).first()
    if assignment:
        assignment.is_active = False
        assignment.save(update_fields=("is_active",))
        _record_organization_action(request, OrganizationAuditLog.ACTION_REMOVE, "team_member", assignment, {"team_id": str(assignment.team_id), "gitlab_user_id": str(assignment.gitlab_user_id)})
        messages.success(request, "Asignación desactivada.")
    return redirect("gitlab:workspace_assignments")


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_deactivate_team(request, team_id):
    team = Team.objects.filter(pk=team_id, is_active=True).first()
    if team:
        member_ids = list(team.members.filter(is_active=True).values_list("pk", flat=True))
        team.is_active = False
        team.save(update_fields=("is_active",))
        team.members.filter(is_active=True).update(is_active=False)
        _record_organization_action(request, OrganizationAuditLog.ACTION_DEACTIVATE, "team", team, {"deactivated_member_ids": [str(item) for item in member_ids]})
        messages.success(request, "Equipo desactivado; sus asignaciones también.")
    return redirect("gitlab:workspace_assignments")


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_deactivate_department(request, department_id):
    department = Department.objects.filter(pk=department_id, is_active=True).first()
    if department:
        team_ids = list(department.teams.filter(is_active=True).values_list("pk", flat=True))
        member_ids = list(TeamMember.objects.filter(team__department=department, is_active=True).values_list("pk", flat=True))
        department.is_active = False
        department.save(update_fields=("is_active",))
        department.teams.filter(is_active=True).update(is_active=False)
        TeamMember.objects.filter(team__department=department, is_active=True).update(is_active=False)
        _record_organization_action(request, OrganizationAuditLog.ACTION_DEACTIVATE, "department", department, {"deactivated_team_ids": [str(item) for item in team_ids], "deactivated_member_ids": [str(item) for item in member_ids]})
        messages.success(request, "Departamento desactivado; equipos y asignaciones también.")
    return redirect("gitlab:workspace_assignments")



@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_assign_project(request):
    form = ProjectTeamAssignmentForm(request.POST)
    if form.is_valid():
        assignment, created = ProjectTeamAssignment.objects.get_or_create(
            project=form.cleaned_data["project"], team=form.cleaned_data["team"],
            defaults={"assigned_by": request.user, "is_active": True},
        )
        if not created and not assignment.is_active:
            assignment.is_active = True
            assignment.assigned_by = request.user
            assignment.save(update_fields=("is_active", "assigned_by"))
        elif not created:
            messages.info(request, "El proyecto ya está asignado a ese equipo.")
            return redirect("gitlab:workspace_assignments")
        _record_organization_action(
            request, OrganizationAuditLog.ACTION_ASSIGN if created else OrganizationAuditLog.ACTION_UPDATE,
            "project_team", assignment,
            {"project_id": str(assignment.project_id), "team_id": str(assignment.team_id), "is_active": True},
        )
        messages.success(request, "Proyecto asignado al equipo.")
    else:
        messages.error(request, "No se pudo asignar el proyecto. Revisa los campos.")
    return redirect("gitlab:workspace_assignments")


@login_required
@user_passes_test(_staff_only)
@require_POST
@transaction.atomic
def workspace_remove_project_assignment(request, assignment_id):
    assignment = ProjectTeamAssignment.objects.filter(pk=assignment_id, is_active=True).select_related("project", "team").first()
    if assignment:
        assignment.is_active = False
        assignment.save(update_fields=("is_active",))
        _record_organization_action(request, OrganizationAuditLog.ACTION_REMOVE, "project_team", assignment, {"project_id": str(assignment.project_id), "team_id": str(assignment.team_id)})
        messages.success(request, "Asignación de proyecto retirada.")
    return redirect("gitlab:workspace_assignments")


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
    today = timezone.localdate()
    default_since = today - timedelta(days=29)
    try:
        since_date = datetime.strptime(request.GET.get("since", ""), "%Y-%m-%d").date()
        until_date = datetime.strptime(request.GET.get("until", ""), "%Y-%m-%d").date()
        if since_date > until_date:
            raise ValueError("Invalid date range")
    except (TypeError, ValueError):
        since_date, until_date = default_since, today

    since = timezone.make_aware(datetime.combine(since_date, time.min), timezone.get_current_timezone())
    until = timezone.make_aware(datetime.combine(until_date + timedelta(days=1), time.min), timezone.get_current_timezone())
    contributor_comparison = compare_contributors(since=since, until=until)
    team_comparison = compare_teams(since=since, until=until)
    interval = request.GET.get("interval", "week")
    if interval not in ("week", "month"):
        interval = "week"
    contribution_series = contribution_timeline(since=since, until=until, interval=interval)
    return render(request, "gitlab/workspace/page.html", _workspace_context(
        "reports", "Informes", "Comparativas de actividad observada por período, equipo y contribuidor.",
        request,
        total_users=GitLabUserRecord.objects.count(),
        total_projects=GitlabProjectModel.objects.count(),
        total_memberships=GitLabMembershipRecord.objects.count(),
        total_events=GitLabWebhookEvent.objects.count(),
        since_date=since_date.isoformat(),
        until_date=until_date.isoformat(),
        contributor_comparison=contributor_comparison,
        team_comparison=team_comparison,
        contribution_series=contribution_series,
        selected_interval=interval,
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
