from django.contrib import admin

from apps.gitlab.models import (
    Department,
    GitLabGroupRecord,
    GitLabMembershipRecord,
    GitLabSyncState,
    GitLabUserRecord,
    GitLabWebhookEvent,
    Team,
    TeamMember,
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
    autocomplete_fields = ("department", "lead")


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("team", "gitlab_user", "local_user", "role", "is_active")
    list_filter = ("team__department", "team", "is_active")
    search_fields = ("gitlab_user__username", "gitlab_user__name", "local_user__username")
    autocomplete_fields = ("team", "gitlab_user", "local_user")


@admin.register(GitLabGroupRecord)
class GitLabGroupRecordAdmin(admin.ModelAdmin):
    list_display = ("full_path", "external_id", "parent", "last_synced_at")
    search_fields = ("name", "full_path", "external_id")
    readonly_fields = ("external_id", "last_synced_at", "created_at", "updated_at")


@admin.register(GitLabUserRecord)
class GitLabUserRecordAdmin(admin.ModelAdmin):
    list_display = ("username", "name", "state", "last_activity_on", "last_synced_at")
    list_filter = ("state",)
    search_fields = ("username", "name", "external_id")
    readonly_fields = ("external_id", "last_synced_at", "created_at", "updated_at")


@admin.register(GitLabMembershipRecord)
class GitLabMembershipRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "group", "scope", "gitlab_project_id", "access_level", "state")
    list_filter = ("scope", "access_level", "state")
    search_fields = ("user__username", "group__full_path", "gitlab_project_id")


@admin.register(GitLabWebhookEvent)
class GitLabWebhookEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "project_id", "author_id", "received_at", "processed_at")
    list_filter = ("event_type",)
    search_fields = ("event_uuid", "project_id", "author_id")
    readonly_fields = ("event_uuid", "event_type", "project_id", "author_id", "occurred_at", "payload", "received_at", "processed_at", "processing_error")


@admin.register(GitLabSyncState)
class GitLabSyncStateAdmin(admin.ModelAdmin):
    list_display = ("resource_type", "resource_key", "status", "last_synced_at", "updated_at")
    list_filter = ("resource_type", "status")
    search_fields = ("resource_key", "last_error")
    readonly_fields = ("resource_type", "resource_key", "cursor", "last_synced_at", "status", "last_error", "updated_at")
