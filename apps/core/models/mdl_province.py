import uuid
from django_softdelete.models import SoftDeleteModel

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.base.models import BaseModel
from apps.core.apps import APP_LABEL

from django.contrib.contenttypes.models import ContentType

from apps.core.middleware import CoreRequestMiddleware

class Province(SoftDeleteModel, models.Model):

    id = models.UUIDField(default=uuid.uuid4, primary_key=True)
    name = models.CharField(max_length=100, null=False)
    owner_id = models.UUIDField(null=True, default=None, blank=True)
    is_enabled = models.BooleanField(default=False, null=False, )
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(null=True, auto_now=True)

    short_name = models.CharField(max_length=50)
    code = models.CharField(max_length=2)


    class Meta:
        indexes = [
            models.Index(fields=['name']),
        ]
        ordering = ['-update_date']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        core_request = CoreRequestMiddleware.get_request()
        if core_request and core_request.user and not self.owner_id:
            self.owner_id = core_request.user.id

        super().save(*args, **kwargs)