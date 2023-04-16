from django_filters import rest_framework as dj_filters
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.decorators import action
from rest_framework import viewsets, filters, status
from rest_framework_datatables.filters import DatatablesFilterBackend
from apps.core.base.api.views import BaseViewSet
from apps.auditlog_manager.api.serializers import AuditLogEntrySerializer
from apps.auditlog_manager.models import AuditLogEntry


class AuditLogEntryViewSet(BaseViewSet):
    queryset = AuditLogEntry.objects.all()
    permission_classes = (IsAuthenticated,)
    serializer_class = AuditLogEntrySerializer
    filter_backends = (dj_filters.DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter,
                       DatatablesFilterBackend)