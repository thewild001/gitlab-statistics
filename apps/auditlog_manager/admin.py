from django.contrib import admin
from auditlog.admin import LogEntry
from auditlog.filters import ResourceTypeFilter
from auditlog.mixins import LogEntryAdminMixin
from .models import AuditLogEntry
from .api.filters import ActorFilter
from apps.core.base.admin import HiddenModelAdmin

class AuditLogEntryAdmin(HiddenModelAdmin, LogEntryAdminMixin):
    list_display = ["created", "resource_url", "action", "msg_short", "user_url"]
    search_fields = [
        "timestamp",
        "object_repr",
        "changes",
        "actor__first_name",
        "actor__last_name",
        "actor__username",
    ]
    list_filter = ["action", ActorFilter, ResourceTypeFilter]
    readonly_fields = ["created", "resource_url", "action", "user_url", "msg"]
    fieldsets = [
        (None, {"fields": ["created", "user_url", "resource_url"]}),
        ("Changes", {"fields": ["action", "msg"]}),
    ]

admin.site.register(AuditLogEntry, AuditLogEntryAdmin)
admin.site.unregister(LogEntry)