import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.core.apps import APP_LABEL



class TraceLog(models.Model):
    """
        TraceLog
    """

    ACTION_CHOICES = (
        ('create', 'create'),
        ('update', 'update'),
        ('view', 'view'),
        ('delete', 'delete')
    )

    id = models.UUIDField(default=uuid.uuid4, primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                                on_delete=models.SET_NULL, null=True,
                                blank=True,
                                related_name='tracelog')
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    device = models.CharField(max_length=30, null=True, blank=True)
    device_type = models.CharField(max_length=50, null=True, blank=True)
    browser = models.CharField(max_length=50, null=True, blank=True)
    browser_version = models.CharField(max_length=50, null=True, blank=True)
    os = models.CharField(max_length=50, null=True, blank=True)
    os_version = models.CharField(max_length=50, null=True, blank=True)
    remote_addr = models.CharField(max_length=50, null=True, blank=True)
    http_referer = models.TextField( null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, null=True, blank=True)


    def __str__(self):
        return f'tracelog-{self.user.username}-{self.timestamp}'

    class Meta:
        ordering = ["-timestamp"]
        app_label = APP_LABEL.lower()
        verbose_name = _('Tracelog')
        verbose_name_plural = _('Tracelogs')
        db_table = f'{APP_LABEL.lower()}_tb_tracelog'

