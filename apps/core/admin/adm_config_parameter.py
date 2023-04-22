import os
from dotenv import dotenv_values

from django.contrib import admin
from django.conf import settings

from apps.core.base.admin import BaseAdmin 
from apps.core.models import ConfigParameter
from apps.core.base.admin import HiddenModelAdmin



def reload_environment():
    """
    Reload enviroment variables.
    """
    configuration = ConfigParameter.all()
    for key, value in configuration.items():
        setattr(settings, key, value)
        

@admin.register(ConfigParameter)    
class ConfigParameterAdmin(HiddenModelAdmin, BaseAdmin):
    search_fields = ('key',)
    fields = ['id', 'key', 'value', 'is_enabled']
    list_display = ['key', 'value', 'owner_id', 'is_enabled', 'create_date', 'update_date']
    list_display_links = ('key',)
    list_per_page = 25
    ordering = ('key',)



    def changelist_view(self, request, extra_context=None):
        """
        Si no hay objetos del modelo en la base de datos, crea los objetos por defecto
        """


        try:

            if self.model.objects.count() == 0:

                # Carga las variables de entorno en un diccionario
                env_variables = dotenv_values(settings.ENV_FILE_PATH)

                parameters = {k: v for k, v in env_variables.items() }

                for key, value in parameters.items():
                    #self.model.objects.create(key=key, value=value)
                    obj, created = self.model.objects.get_or_create(key=key, defaults={'value': value,})

        except(Exception):
            pass

        # reload values in app    
        reload_environment()

        return super().changelist_view(request, extra_context=extra_context)

