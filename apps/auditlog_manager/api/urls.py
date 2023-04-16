from django.urls import path, include
from rest_framework import routers

from . import views

app_name = 'auditlog_api'


router = routers.DefaultRouter()
router.register(r'auditlog_entry', views.AuditLogEntryViewSet, basename='auditlog_entry'),

urlpatterns = [
    path('', include(router.urls)),
]