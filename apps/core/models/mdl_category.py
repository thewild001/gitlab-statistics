
from django.utils.translation import gettext_lazy as _
from django.db.models.signals import pre_save, post_delete
from treenode.models import TreeNodeModel

from apps.core.base.models import BaseModel
from apps.core.apps import APP_LABEL

from auditlog.models import AuditlogHistoryField
from auditlog.registry import auditlog


class Category(BaseModel, TreeNodeModel):
    """
            Category model
    """
    history = AuditlogHistoryField()

    # the field used to display the model instance
    # default value 'pk'
    treenode_display_field = "name"

    
    def __str__(self) :
        return self.name

    class Meta(TreeNodeModel.Meta):
        app_label = APP_LABEL.lower()
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        db_table = f'{APP_LABEL.lower()}_tb_category'

auditlog.register(Category)