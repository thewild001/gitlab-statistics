import uuid
from auditlog.models import AuditlogHistoryField
from auditlog.registry import auditlog

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.base.models import PolymorphicSaveMixin, BaseModel
from apps.gitlab.apps import APP_LABEL


class GitlabProjectModel(BaseModel):
    """
        GitlabProject
    """

    history = AuditlogHistoryField()
    gitlab_project_id = models.CharField(max_length=10)


    def __str__(self):
        return f'{self.name}'

    class Meta:
        ordering = ["-create_date"]
        app_label = APP_LABEL.lower()
        verbose_name = _('Gitlab project')
        verbose_name_plural = _('Gitlab projects')
        db_table = f'{APP_LABEL.lower()}_tb_gitlab_project'


auditlog.register(GitlabProjectModel)