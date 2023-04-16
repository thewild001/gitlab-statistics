from auditlog.models import LogEntry

class AuditLogEntry(LogEntry):
    class Meta:
        proxy = True
        ordering = ['-timestamp']
