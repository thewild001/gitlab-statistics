import uuid
from polymorphic.models import PolymorphicModel
from django_softdelete.models import SoftDeleteModel

from django.db import models
from django.contrib.contenttypes.models import ContentType
from apps.core.middleware import CoreRequestMiddleware
from apps.core.base.managers import CommonManager


class PolymorphicSaveMixin:
    def save(self, *args, **kwargs):
        if not self.polymorphic_ctype_id:
            self.polymorphic_ctype = ContentType.objects.get_for_model(type(self))
        super().save(*args, **kwargs)

class BaseModel(PolymorphicModel, SoftDeleteModel):
    """
    Class BaseModel.
    """
    id = models.UUIDField(default=uuid.uuid4, primary_key=True)
    name = models.CharField(max_length=100, null=False)
    owner_id = models.UUIDField(null=True, default=None, blank=True)
    is_enabled = models.BooleanField(default=False, null=False, )
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(null=True, auto_now=True)
    
    # Establece un valor predeterminado para polymorphic_ctype_id,
    # como el id de la subclase más común
    polymorphic_ctype_id = models.PositiveIntegerField(default=None, null=True, blank=True)

    # Following fields will be added automatically
    # is_deleted
    # deleted_at
    
    # Following managers will be added automatically
    # objects = SoftDeleteManager()
    # deleted_objects = DeletedManager()

    class Meta:
        abstract = True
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

        if not self.polymorphic_ctype_id:
            self.polymorphic_ctype = ContentType.objects.get_for_model(type(self)) 

        super().save(*args, **kwargs)

   

    @staticmethod
    def has_read_permission(request):
        return True

    @staticmethod
    def has_object_read_permission(request):
        return True

    @staticmethod
    def has_write_permission(request):
        return True

    @staticmethod
    def has_create_permission(request):
        return True