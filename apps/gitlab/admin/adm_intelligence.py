from django.contrib import admin

from apps.gitlab.models import (
    Department, GitLabGroupRecord, GitLabMembershipRecord, GitLabSyncState, OrganizationAuditLog,
    GitLabUserRecord, GitLabWebhookEvent, Team, TeamMember, ProjectTeamAssignment, GitLabCommitRecord, GitLabAuthorIdentityMapping,
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "lead", "is_active")
    list_filter = ("department", "is_active")
    search_fields = ("name", "slug", "department__name")


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("team", "gitlab_user", "local_user", "role", "is_active")
    list_filter = ("team__department", "team", "is_active")
    search_fields = ("gitlab_user__username", "gitlab_user__name", "local_user__username")


@admin.register(GitLabGroupRecord)
class GitLabGroupRecordAdmin(admin.ModelAdmin):
    list_display = ("full_path", "external_id", "parent", "last_synced_at")
    search_fields = ("name", "full_path")
    readonly_fields = ("external_id", "last_synced_at", "created_at", "updated_at")


@admin.register(GitLabUserRecord)
class GitLabUserRecordAdmin(admin.ModelAdmin):
    list_display = ("username", "name", "state", "last_activity_on", "last_synced_at")
    list_filter = ("state",)
    search_fields = ("username", "name")
    readonly_fields = ("external_id", "last_synced_at", "created_at", "updated_at")


@admin.register(GitLabMembershipRecord)
class GitLabMembershipRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "group", "scope", "gitlab_project_id", "access_level", "state")
    list_filter = ("scope", "access_level", "state")
    search_fields = ("user__username", "group__full_path")


@admin.register(GitLabWebhookEvent)
class GitLabWebhookEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "project_id", "author_id", "received_at", "processed_at")
    list_filter = ("event_type",)
    search_fields = ("event_uuid", "event_type")
    readonly_fields = ("event_uuid", "event_type", "project_id", "author_id", "occurred_at", "payload", "received_at", "processed_at", "processing_error")


@admin.register(GitLabSyncState)
class GitLabSyncStateAdmin(admin.ModelAdmin):
    list_display = ("resource_type", "resource_key", "status", "last_synced_at", "updated_at")
    list_filter = ("resource_type", "status")
    search_fields = ("resource_key", "last_error")
    readonly_fields = ("resource_type", "resource_key", "cursor", "last_synced_at", "status", "last_error", "updated_at")


@admin.register(OrganizationAuditLog)
class OrganizationAuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "entity_type", "entity_label")
    list_filter = ("action", "entity_type", "created_at")
    search_fields = ("entity_label", "entity_id", "actor__username")
    readonly_fields = ("actor", "action", "entity_type", "entity_id", "entity_label", "changes", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ProjectTeamAssignment)
class ProjectTeamAssignmentAdmin(admin.ModelAdmin):
    list_display = ("project", "team", "assigned_by", "is_active", "assigned_at")
    list_filter = ("is_active", "team__department")
    search_fields = ("project__name", "team__name")


@admin.register(GitLabCommitRecord)
class GitLabCommitRecordAdmin(admin.ModelAdmin):
    list_display = ("sha", "project", "gitlab_user", "author_name", "authored_at", "fetched_at")
    list_filter = ("project",)
    search_fields = ("sha", "author_name", "gitlab_user__username")
    readonly_fields = tuple(field.name for field in GitLabCommitRecord._meta.fields)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False



@admin.register(GitLabAuthorIdentityMapping)
class GitLabAuthorIdentityMappingAdmin(admin.ModelAdmin):
    list_display = ("gitlab_user", "email_fingerprint", "is_active", "verified_by", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("gitlab_user__username", "gitlab_user__name", "email_fingerprint")
    readonly_fields = ("created_at", "updated_at")

    def save_model(self, request, obj, form, change):
        if not obj.verified_by_id:
            obj.verified_by = request.user
        super().save_model(request, obj, form, change)
