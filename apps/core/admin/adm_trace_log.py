from django.contrib import admin

from apps.core.base.admin import BaseAdmin 
from apps.core.models import TraceLog

class TraceLogAdmin(BaseAdmin):
    search_fields = ('user__username',)
    list_display = ['timestamp', 'user', 'action', 'device', 'browser', 'os', 'remote_addr', 'http_referer']
    list_filter = ('user__username', 'action', 'device', 'browser', 'os', )


admin.site.register(TraceLog, TraceLogAdmin)
