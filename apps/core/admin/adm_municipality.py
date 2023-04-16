from django.contrib import admin

from apps.core.base.admin import BaseAdmin 
from apps.core.models import Municipality

class MunicipalityAdmin(BaseAdmin):
    search_fields = ('name',)
    fields = ['id', 'name', 'code', 'province', 'is_enabled']
    list_display = ['name', 'code', 'province', 'owner_id', 'is_enabled', 'create_date', 'update_date']

admin.site.register(Municipality, MunicipalityAdmin)