from django.utils.translation import gettext_lazy as _
from apps.core.base.api.serializers import BaseModelSerializer

from auditlog.models import LogEntry
from apps.auditlog_manager.models import AuditLogEntry


class AuditLogEntrySerializer(BaseModelSerializer):
    class Meta:
        model = AuditLogEntry
        fields = '__all__'
