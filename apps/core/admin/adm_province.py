from django.contrib import admin

from apps.core.base.admin import BaseAdmin 
from apps.core.models import Province

class ProvinceAdmin(BaseAdmin):
    search_fields = ('name',)
    fields = ['id', 'name', 'code', 'short_name', 'is_enabled']
    list_display = ['name', 'code', 'short_name', 'owner_id', 'is_enabled', 'create_date', 'update_date']

admin.site.register(Province, ProvinceAdmin)
