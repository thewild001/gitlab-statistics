from rest_framework import filters
from django_filters import rest_framework as dj_filters
from dry_rest_permissions.generics import DRYPermissionFiltersBase


class IsOwnerOrAdminFilter(filters.BaseFilterBackend):
    """
    Filter that only allows users to see their own objects.
    """
    def filter_queryset(self, request, queryset, view):
        if request.user.username == 'admin':
            return queryset

        return queryset.filter(owner_id=request.user.id)


class ProjectFilterBackend(DRYPermissionFiltersBase):
    def filter_list_queryset(self, request, queryset, view):
        """
        Limits all list requests to only be seen by the owners or creators.
        """
        return queryset.filter(owner_id=request.user.id)



class BaseAkFilterSet(dj_filters.FilterSet):
    """When initialized, adds in filters labels, its related model url address.

    Usage: 
    
    For generated filters it will search automatically its related model, the first 
    viewset with this model in the queryset, and then look for the list
    url endpoint.
    
    For declared filters it can be added an attribute 'related_model' which 
    would be the model to look and then follow next steps as with generated filters.
    Example:

        from core.models import EducationLevelType

        ...

        education_level_type = filters.UUIDFilter(label='Nivel educativo',
            method='by_education_level_type')
        education_level_type.related_model = EducationLevelType

        ...

    Asumptions:
        
        * The locations of (api) views and urls for every app.
        * Only one endpoint for each model.
    """
    def __init__(self, data=None, queryset=None, *, request=None, prefix=None):
        super().__init__(data=data, queryset=queryset, request=request, prefix=prefix)
        
        if settings.DEBUG:
            from core.api.generics.generic import BaseAkViewSet

            mdl = self.Meta().model

            for __, filter in self.filters.items():
                try:
                    mdl_attribute = getattr(mdl, filter.field_name)
                    attribute_field = mdl_attribute.field
                    field_class = attribute_field.__class__
                    class_name = field_class.__name__
                except AttributeError:
                    try:
                        related_mdl = filter.related_model
                    except AttributeError:
                        continue
                else:
                    if class_name in django_related_fields.__dir__():
                        attribute_field = mdl_attribute.field
                        related_mdl = attribute_field.related_model
                    else:
                        continue
                
                if related_mdl:
                    module_name = related_mdl.__module__
                    app_name = module_name.split(".")[0]

                    lcls = locals()
                    code = f"import {app_name}.api.views; api_views = {app_name}.api.views"
                    exec(code, globals(), lcls) 
                    api = lcls['api_views']
                    viewset_name = None
                    for view_name, view in api.__dict__.items():
                        if type(view) == type and view.__base__ in (BaseAkViewSet, AutoPrefetchViewSetMixin):
                            if view.queryset.model == related_mdl:
                                viewset_name = view_name
                                break
                    
                    code = f'import {app_name}.api.urls; api_urls = {app_name}.api.urls' 
                    exec(code, globals(), lcls)
                    api = lcls['api_urls']
                    router = api.router
                    url_not_found = False
                    related_mdl_url = None
                    if viewset_name:
                        for url in router.urls:
                            if viewset_name in url.lookup_str:
                                if "list" in url.name:
                                    viewset_name_list = url.name
                                    try:
                                        related_mdl_url = reverse(f"{api.app_name}:{viewset_name_list}")
                                        break
                                    except Exception as e:
                                        url_not_found = True
                                        break
                        
                    if related_mdl_url and not url_not_found:
                        if not filter.label:
                            filter.label = _(filter.field_name).capitalize()
                            
                        filter.label += f" ({related_mdl_url})"
                    else:
                        filter.label += f" (?)"

