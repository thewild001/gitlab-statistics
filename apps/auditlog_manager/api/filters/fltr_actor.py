from django.contrib.admin import SimpleListFilter

class ActorFilter(SimpleListFilter):
    title = "Actor"
    parameter_name = "Actor"

    def lookups(self, request, model_admin):
        qs = model_admin.get_queryset(request)
        actors = qs.values_list("actor_id", "actor__username")
        return list(actors.order_by("actor").distinct())

    def queryset(self, request, queryset):
        if self.value() is None:
            return queryset
        return queryset.filter(actor_id=self.value())