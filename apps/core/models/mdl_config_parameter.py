import os
import uuid
from dotenv import dotenv_values
from treenode.models import TreeNodeModel
from auditlog.models import AuditlogHistoryField
from auditlog.registry import auditlog

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db.models.signals import pre_save, post_delete
from django.core.exceptions import ObjectDoesNotExist
from django_softdelete.models import SoftDeleteModel

from apps.core.middleware import CoreRequestMiddleware

from apps.core.apps import APP_LABEL

class ConfigParameter(SoftDeleteModel, models.Model):
    
    id = models.UUIDField(default=uuid.uuid4, primary_key=True)
    owner_id = models.UUIDField(null=True, default=None, blank=True)
    is_enabled = models.BooleanField(default=False, null=False, )
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(null=True, auto_now=True)


    key = models.CharField(max_length=255, unique=True)
    value = models.CharField(max_length=255)

    # Following fields will be added automatically
    # is_deleted
    # deleted_at

    # Following managers will be added automatically
    # objects = SoftDeleteManager()
    # deleted_objects = DeletedManager()


    def __str__(self):
        return self.key

    class Meta:
        verbose_name = 'Variable de entorno'
        verbose_name_plural = 'Variables de entorno'
        indexes = [
            models.Index(fields=['key']),
        ]
        ordering = ['-update_date']


    def save(self, *args, **kwargs):
        core_request = CoreRequestMiddleware.get_request()
        if core_request and core_request.user and not self.owner_id:
            self.owner_id = core_request.user.id

        super().save(*args, **kwargs)



    @classmethod
    def get(cls, key, default=None):
        """
        Devuelve el valor del parámetro o el valor por defecto si no se encuentra el parámetro.
        """
        try:
            parameter = cls.objects.get(key=key)
            return parameter.value
        except ObjectDoesNotExist:
            return default

    @classmethod
    def all(cls):
        """
        Devuelve un diccionario con todas las claves y valores de parámetros
        """

        try:

            if self.model.objects.count() == 0:

                # Carga las variables de entorno en un diccionario
                env_variables = dotenv_values(os.path.join(settings.BASE_DIR, 'variables.env'))

                parameters = {k: v for k, v in env_variables.items() }

                for key, value in parameters.items():
                    #self.model.objects.create(key=key, value=value)
                    obj, created = self.model.objects.get_or_create(key=key, defaults={'value': value,})

        except(Exception):
            pass

        parameters = cls.objects.all()

        return { parameter.key: parameter.value for parameter in parameters}


        