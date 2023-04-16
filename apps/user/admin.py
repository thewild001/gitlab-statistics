from django.contrib import admin

from apps.core.base.admin import BaseAdmin

from .models import User, UserProfile

from rest_framework_simplejwt import token_blacklist

# Custom OutstandingTokenAdmin to get delete permision,
# necessary to delete users...
class OutstandingTokenAdmin(token_blacklist.admin.OutstandingTokenAdmin):

    def has_delete_permission(self, *args, **kwargs):
        return True

# Change the default OutstandingTokenAdmin by the custom one.
admin.site.unregister(token_blacklist.models.OutstandingToken)
admin.site.register(token_blacklist.models.OutstandingToken, OutstandingTokenAdmin)

class UserProfileAdmin(BaseAdmin):
    #fields = ['name', 'is_disable']
    list_display = ['get_full_name', 'photo', 'owner_id', 'is_disable']

    def get_full_name(self, obj):
        obj.user.first_name + ' '+ obj.user.last_name

admin.site.register(UserProfile, UserProfileAdmin)

class UserAdmin(BaseAdmin):
    #fields = ['name', 'is_disable']
    list_display = ['username', 'first_name', 'last_name', 'email', 'last_login', 'owner_id', 'is_active']
    

admin.site.register(User, UserAdmin)