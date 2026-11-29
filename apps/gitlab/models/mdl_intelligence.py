import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class GitLabGroupRecord(models.Model):
    """Cached representation of a GitLab group in the configured hierarchy."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    external_id = models.PositiveBigIntegerField(unique=True, db_index=True)
    name = models.CharField(max_length=255)
    full_path = models.CharField(max_length=512, unique=True)
    web_url = models.URLField(max_length=1024, blank=True)
    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="children",
    )
    last_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("full_path",)
        indexes = [models.Index(fields=("parent", "name"), name="gitlab_group_parent_name_idx")]

    def __str__(self):
        return self.full_path


class GitLabUserRecord(models.Model):
    """GitLab identity, kept separate from the application's login account."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    external_id = models.PositiveBigIntegerField(unique=True, db_index=True)
    username = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255, blank=True)
    state = models.CharField(max_length=32, blank=True)
    avatar_url = models.URLField(max_length=1024, blank=True)
    web_url = models.URLField(max_length=1024, blank=True)
    last_activity_on = models.DateField(null=True, blank=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("username",)

    def __str__(self):
        return f"{self.username} ({self.external_id})"


class GitLabMembershipRecord(models.Model):
    """Observed group/project membership and GitLab access level."""

    SCOPE_GROUP = "group"
    SCOPE_PROJECT = "project"
    SCOPE_CHOICES = ((SCOPE_GROUP, "Group"), (SCOPE_PROJECT, "Project"))

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        GitLabUserRecord, on_delete=models.CASCADE, related_name="memberships"
    )
    group = models.ForeignKey(
        GitLabGroupRecord, null=True, blank=True, on_delete=models.CASCADE,
        related_name="memberships",
    )
    scope = models.CharField(max_length=16, choices=SCOPE_CHOICES)
    gitlab_project_id = models.PositiveBigIntegerField(null=True, blank=True)
    access_level = models.PositiveSmallIntegerField()
    state = models.CharField(max_length=32, default="active")
    expires_at = models.DateField(null=True, blank=True)
    observed_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("user", "group"),
                condition=Q(scope="group"),
                name="uniq_gitlab_group_membership",
            ),
            models.UniqueConstraint(
                fields=("user", "gitlab_project_id"),
                condition=Q(scope="project"),
                name="uniq_gitlab_project_membership",
            ),
            models.CheckConstraint(
                condition=(
                    Q(scope="group", group__isnull=False, gitlab_project_id__isnull=True)
                    | Q(scope="project", group__isnull=False, gitlab_project_id__isnull=False)
                ),
                name="valid_gitlab_membership_scope",
            ),
        ]
        indexes = [
            models.Index(fields=("scope", "access_level"), name="gitlab_member_scope_access_idx"),
            models.Index(fields=("gitlab_project_id",), name="gitlab_member_project_idx"),
        ]


class Department(models.Model):
    """Application-owned organizational department."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Team(models.Model):
    """Application-owned team associated with a department."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="teams"
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140)
    description = models.TextField(blank=True)
    lead = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="led_gitlab_teams",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("department__name", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("department", "slug"), name="uniq_team_slug_per_department"
            )
        ]

    def __str__(self):
        return f"{self.department.name} / {self.name}"


class TeamMember(models.Model):
    """Explicit mapping between an organizational team and a GitLab identity."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="members")
    gitlab_user = models.ForeignKey(
        GitLabUserRecord, on_delete=models.CASCADE, related_name="team_assignments"
    )
    local_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="gitlab_team_assignments",
    )
    role = models.CharField(max_length=80, blank=True)
    is_active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("team", "gitlab_user"), name="uniq_gitlab_user_per_team"
            )
        ]


class GitLabWebhookEvent(models.Model):
    """Durable, idempotent inbox for GitLab webhook deliveries."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_uuid = models.CharField(max_length=128, unique=True, null=True, blank=True)
    event_type = models.CharField(max_length=100, db_index=True)
    project_id = models.PositiveBigIntegerField(null=True, blank=True, db_index=True)
    author_id = models.PositiveBigIntegerField(null=True, blank=True, db_index=True)
    occurred_at = models.DateTimeField(null=True, blank=True)
    payload = models.JSONField(default=dict)
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processing_error = models.TextField(blank=True)

    class Meta:
        ordering = ("-received_at",)


class GitLabSyncState(models.Model):
    """Checkpoint and status for an incremental or reconciliation sync."""

    STATUS_PENDING = "pending"
    STATUS_RUNNING = "running"
    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"
    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_RUNNING, "Running"),
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILED, "Failed"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    resource_type = models.CharField(max_length=64)
    resource_key = models.CharField(max_length=255)
    cursor = models.CharField(max_length=255, blank=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    last_error = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("resource_type", "resource_key"),
                name="uniq_gitlab_sync_resource",
            )
        ]


class OrganizationAuditLog(models.Model):
    """Immutable record of organization-management actions performed in the workspace."""

    ACTION_CREATE = "create"
    ACTION_UPDATE = "update"
    ACTION_DEACTIVATE = "deactivate"
    ACTION_ASSIGN = "assign"
    ACTION_REMOVE = "remove"
    ACTION_CHOICES = (
        (ACTION_CREATE, "Create"),
        (ACTION_UPDATE, "Update"),
        (ACTION_DEACTIVATE, "Deactivate"),
        (ACTION_ASSIGN, "Assign"),
        (ACTION_REMOVE, "Remove"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="gitlab_organization_actions",
    )
    action = models.CharField(max_length=16, choices=ACTION_CHOICES)
    entity_type = models.CharField(max_length=32)
    entity_id = models.UUIDField()
    entity_label = models.CharField(max_length=255)
    changes = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("entity_type", "entity_id"), name="org_audit_entity_idx"),
            models.Index(fields=("actor", "created_at"), name="org_audit_actor_time_idx"),
        ]

    def __str__(self):
        return f"{self.action} {self.entity_type}: {self.entity_label}"


class ProjectTeamAssignment(models.Model):
    """Application-owned mapping between a GitLab project and an organizational team."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        "gitlab.GitlabProjectModel", on_delete=models.CASCADE,
        related_name="team_assignments",
    )
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="project_assignments")
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="gitlab_project_team_assignments",
    )
    is_active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("project", "team"), name="uniq_project_team_assignment")
        ]
        ordering = ("project__name", "team__name")

    def __str__(self):
        return f"{self.project.name} / {self.team.name}"


class GitLabCommitRecord(models.Model):
    """Normalized GitLab commit metadata; raw author email is deliberately not retained."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        "gitlab.GitlabProjectModel", on_delete=models.CASCADE,
        related_name="contribution_commits",
    )
    gitlab_user = models.ForeignKey(
        GitLabUserRecord, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="contribution_commits",
    )
    sha = models.CharField(max_length=40)
    author_name = models.CharField(max_length=255, blank=True)
    author_email_hash = models.CharField(max_length=64, blank=True)
    authored_at = models.DateTimeField(null=True, blank=True, db_index=True)
    committed_at = models.DateTimeField(null=True, blank=True)
    additions = models.PositiveIntegerField(null=True, blank=True)
    deletions = models.PositiveIntegerField(null=True, blank=True)
    total_changes = models.PositiveIntegerField(null=True, blank=True)
    web_url = models.URLField(max_length=1024, blank=True)
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("project", "sha"), name="uniq_gitlab_commit_per_project")
        ]
        indexes = [
            models.Index(fields=("gitlab_user", "authored_at"), name="gl_commit_user_date_idx"),
            models.Index(fields=("project", "authored_at"), name="gl_commit_project_date_idx"),
        ]
        ordering = ("-authored_at",)

    def __str__(self):
        return f"{self.project} / {self.sha[:10]}"



class GitLabAuthorIdentityMapping(models.Model):
    """Staff-verified mapping from a commit author email fingerprint to a GitLab identity."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email_fingerprint = models.CharField(max_length=64, unique=True, db_index=True)
    gitlab_user = models.ForeignKey(
        GitLabUserRecord, on_delete=models.CASCADE, related_name="author_identity_mappings"
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="verified_gitlab_author_mappings",
    )
    is_active = models.BooleanField(default=True)
    notes = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("gitlab_user__username",)

    def __str__(self):
        return f"{self.gitlab_user.username} · {self.email_fingerprint[:10]}"
