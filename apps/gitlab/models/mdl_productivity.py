import uuid
from auditlog.models import AuditlogHistoryField
from auditlog.registry import auditlog

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.base.models import BaseModel
from apps.gitlab.apps import APP_LABEL
from apps.gitlab.models import GitlabProjectModel


class ProductivityModel(BaseModel):
    """
        Productivity
    """
    history = AuditlogHistoryField()
    gitlab_project = models.ForeignKey(GitlabProjectModel, on_delete=models.CASCADE)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()


    def __str__(self):
        return f'Productivity-{self.gitlab_project.name}'

    class Meta:
        ordering = ["-start_date"]
        app_label = APP_LABEL.lower()
        verbose_name = _('Productivity')
        verbose_name_plural = _('Productivities')
        db_table = f'{APP_LABEL.lower()}_tb_productivity'


auditlog.register(ProductivityModel)