#from rest_framework import filters
#from dry_rest_permissions.generics import DRYPermissionFiltersBase

import django_filters

from apps.core.models import Municipality


class MunicipalityFilter(django_filters.rest_framework.FilterSet):

    class Meta:
        model = Municipality
        fields = ('province', 'short_name')




#class IsOwnerOrAdminFilter(filters.BaseFilterBackend):
#     """
#     Filter that only allows users to see their own objects.
#     """
#     def filter_queryset(self, request, queryset, view):
#         if request.user.username == 'admin':
#             return queryset
#
#         return queryset.filter(owner_id=request.user.id)


# class ProjectFilterBackend(DRYPermissionFiltersBase):
#     def filter_list_queryset(self, request, queryset, view):
#         """
#         Limits all list requests to only be seen by the owners or creators.
#         """
#         return queryset.filter(owner_id=request.user.id)
