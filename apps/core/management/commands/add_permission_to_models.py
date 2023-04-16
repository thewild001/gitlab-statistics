from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType

class Command(BaseCommand):
    help = 'Adds a new permission to all models in an app list.'

    def add_arguments(self, parser):

        parser.add_argument(
            'permission_codename',
             type=str,
             action='store',
             help='The codename of the new permission.'
        ) 
        parser.add_argument(
            'permission_name',
             type=str, 
             action='store',
             help='The readable name of the new permission.'
        )

        parser.add_argument(
            'app_labels',
            nargs='+',
            type=str,
            help='Space separated list of application names.'
            )
        
    def create_permission_aux(self, app_label, model_name, permission_codename_model, permission_name):

        try:
            Permission.objects.get(codename=permission_codename_model)
            self.stderr.write(self.style.ERROR(f"El permiso <{permission_codename_model}> ya existe."))
            return
        except Permission.DoesNotExist:
            
            c_type = ContentType.objects.get(app_label=app_label, model=model_name)

            new_permission = Permission.objects.create(
                codename=permission_codename_model,
                name=permission_name,
                content_type=c_type)

            self.stdout.write(self.style.SUCCESS(f"Se ha creado el nuevo permiso {permission_codename_model}: {permission_name}."))
            return new_permission

    def handle(self, *args, **options):

        # Obtener la lista de aplicaciones especificadas
        app_labels = options['app_labels']
        app_configs = [apps.get_app_config(label) for label in app_labels]
        permission_codename = str(options['permission_codename']).replace(' ','-')
        permission_name = options['permission_name']

        
        # Agregar el permiso a todos los modelos en cada aplicación
        for app_config in app_configs:
            current_app_label = str(app_config.name).lower()
            self.stdout.write(self.style.SUCCESS(f"--- APP: {current_app_label} ---"))
            
            for model in app_config.get_models():
                current_model_name = str(model.__name__).lower()
                current_permission_codename_model = permission_codename +'_'+ current_model_name
                perm = self.create_permission_aux(current_app_label, current_model_name, current_permission_codename_model, permission_name)
                if isinstance(perm, Permission):
                    model._meta.permissions.append((current_permission_codename_model, permission_name))
                    self.stdout.write(self.style.SUCCESS(f"Se ha agregado el permiso <{current_permission_codename_model}> al modelo <{model.__name__}>."))

        