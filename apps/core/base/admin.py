from django.urls import reverse, include, path, re_path
from django.contrib import admin
from guardian.admin import GuardedModelAdmin
from django_extensions.admin import ForeignKeyAutocompleteAdmin
from django.template.response import TemplateResponse
from django.http import HttpResponseRedirect


# Register your models here.

class BaseAdmin(GuardedModelAdmin, ForeignKeyAutocompleteAdmin):

    exclude = ('owner_id',)

    def save_model(self, request, obj, form, change):
        if hasattr(obj, 'owner_id'):
            if not obj.owner_id:
                obj.owner_id = request.user.id

        super().save_model(request, obj, form, change)


    def get_urls(self):
            urls = super().get_urls()
            custom_urls = [
                path(
                    r'soft_deleted_objects/',
                    self.admin_site.admin_view(self.soft_deleted_objects),
                    name='soft-deleted',
                ),
            ]
            return custom_urls + urls

    def soft_deleted_objects(self, request):

            context = ""
            response = super(BaseAdmin, self).changelist_view(request, context)
            qs = self.model.deleted_objects.all().order_by('-deleted_at')

            if request.GET.get('q'):
                qs = self.model.deleted_objects.filter(name__contains=request.GET.get('q')).order_by('-deleted_at')

            action = request.POST.get('action') if request.POST.get('action') else None

            if request.method == 'POST':
                if action == "empty":
                    return HttpResponseRedirect(request.build_absolute_uri())

                if action == "restore_selected":
                    for obj in request.POST.getlist('checkbox-deleted'):
                        qs = (self.model.deleted_objects.get(id=obj)).restore()
                    return HttpResponseRedirect(request.build_absolute_uri())

                else:
                    obj = request.POST.get('restore')
                    qs=(self.model.deleted_objects.get(id=obj)).restore()
                    return HttpResponseRedirect(request.build_absolute_uri())

            extra_content = {
                'qs': qs,
                'title': f"Seleccione {str(self.model._meta.verbose_name_plural)} a restaurar",
                'name': str(self.model._meta.verbose_name_plural),
                'result_count': qs.count(),
            }

            response.context_data.update(extra_content)

            return TemplateResponse(
                request,
                'core/deleted_objects.html',
                response.context_data,
            )




class HiddenModelAdmin(BaseAdmin):
    def get_model_perms(self, *args, **kwargs):
        """
        Return empty perms dict thus hiding the model from admin index.
        """
        return {}
