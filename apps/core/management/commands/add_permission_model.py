from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType

class Command(BaseCommand):
    help = 'Add a new permission to an app model.'

    def add_arguments(self, parser):

        parser.add_argument(
            'app_label', 
            type=str,
            action='store',
            help='Application name.'
        )

        parser.add_argument(
            'model_name', 
            type=str,
            action='store',
            help='Model name.'
        )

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
        


    def handle(self, *args, **options):

        # Get list of specified applications
        app_label = str(options['app_label']).lower()
        app_config = apps.get_app_config(app_label) 
        model_name = str(options['model_name']).lower()

        # Create the new permission
        permission_codename = str(options['permission_codename']).replace(' ','-')
        permission_codename_model = permission_codename +'_'+ model_name
        permission_name = options['permission_name']


        try:
            Permission.objects.get(codename=permission_codename_model)
            self.stderr.write(self.style.ERROR(f"El permiso {permission_codename_model} ya existe."))
            return
        except Permission.DoesNotExist:
            
            c_type = ContentType.objects.get(app_label=app_label, model=model_name)

            new_permission = Permission.objects.create(
                codename=permission_codename_model,
                name=permission_name,
                content_type=c_type)

            self.stdout.write(self.style.SUCCESS(f"Se ha creado el nuevo permiso {permission_codename_model}: {permission_name}."))
   

        # Agregar el permiso al modelo de la aplicación
        for model in app_config.get_models():
            if str(model.__name__).lower() == model_name:
                model._meta.permissions.append((permission_codename_model, permission_name))
                self.stdout.write(self.style.SUCCESS(f"Se ha agregado el permiso {permission_codename_model} a {model.__name__}."))

