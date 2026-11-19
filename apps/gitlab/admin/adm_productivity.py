
import datetime
import gitlab
from django.conf import settings

from admin_object_actions.admin import ModelAdminObjectActionsMixin
from django.contrib import admin, messages
from django.shortcuts import render
from django import forms

from apps.core.base.admin import BaseAdmin
from apps.gitlab.models import GitlabProjectModel, ProductivityModel
from import_export.admin import ExportActionMixin
import logging

logger = logging.getLogger(__name__)

@admin.register(ProductivityModel)
class ProductivityModelAdmin(ExportActionMixin, ModelAdminObjectActionsMixin, BaseAdmin):
    search_fields = ('gitlab_project__name', 'name', )
    fields = ['gitlab_project', 'start_date', 'end_date', 'display_object_actions_detail']
    list_display = ['gitlab_project', 'start_date', 'end_date', 'display_object_actions_list']
    list_filter = ('gitlab_project', 'create_date', 'update_date', )
    readonly_fields = (
        'id',
        'display_object_actions_detail',
    )

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        form.base_fields["gitlab_project"].label = "Proyecto:"
        form.base_fields["start_date"].label = "Fecha de inicio:"
        form.base_fields["start_date"].required = False
        form.base_fields["start_date"].input_formats = ['%d/%m/%Y']
        form.base_fields["end_date"].label = "Fecha de fin:"
        form.base_fields["end_date"].required = True
        return form

    def display_object_actions_list(self, obj=None):
        return self.display_object_actions(obj, list_only=True)

    display_object_actions_list.short_description = 'Actions'

    def display_object_actions_detail(self, obj=None):
        return self.display_object_actions(obj, detail_only=True)

    display_object_actions_detail.short_description = 'Actions'

    object_actions = [
        {
            'slug': 'Productivity',
            # 'verbose_name': 'Productivity',
            'verbose_name_past': 'visualized',
            'form_method': 'GET',
            # 'function': 'reports',
            'view': 'show_productivity',
            'permission': 'view',
        },
    ]

    def show_productivity(self, request, **kwargs):
        object_id = kwargs.get('object_id')

        productivity_obj = ProductivityModel.objects.get(id=object_id)
        gitlab_project_obj = productivity_obj.gitlab_project

        # Configurar el cliente de la API de GitLab
        TOKEN_DE_ACCESO = settings.GITLAB_TOKEN  # desde variable de entorno GITLAB_TOKEN

        gl = gitlab.Gitlab(settings.GITLAB_URL, private_token=TOKEN_DE_ACCESO)

        # Configurar el proyecto y el rango de fechas para el reporte de productividad
        project_id = gitlab_project_obj.gitlab_project_id

        # Obtener los usuarios del proyecto
        project = gl.projects.get(project_id)
        users = project.members.list(get_all=True, all=True)

        role = {
            10: 'GUEST',
            20: 'REPORTER',
            30: 'DEVELOPER',
            40: 'MAINTAINER',
            50: 'OWNER',
        }

        project_members = [{
            'id': user.id,
            'name': user.name.lower(),
            'username': user.username,
            # 'email': user.email,
            'avatar_url': user.avatar_url,
            'web_url': user.web_url,
            'state': user.state,
            'access_level': user.access_level,
            'role': role[user.access_level]
        } for user in users]

        now = datetime.datetime.now()


        start_date = productivity_obj.start_date
        end_date = productivity_obj.end_date
        hace30dias = now - datetime.timedelta(days=30)

        dev_roles = {
            30: 'DEVELOPER',
            40: 'MAINTAINER',
            50: 'OWNER',
        }

        productivity = {}
        # Inicializa el diccionario para almacenar los datos de productividad de cada usuario
        for user in users:
            if user.access_level in dev_roles:
                productivity[user.username] = {}

        _dates = []

        # Obtener los commits realizados por cada usuario en el rango de fechas especificado
        for user in project_members:
            _username = str(user['username'])
            if user['access_level'] in dev_roles:
                commits = project.commits.list(
                    get_all=True, all=True,
                    since=start_date,
                    until=end_date)

                data = {
                    'total': len(commits),
                    'name': user['name'].lower(),
                    # 'email': user['email'],
                    'username': user['username'],
                    'avatar_url': user['avatar_url'],
                    'web_url': user['web_url']
                }

                productivity[_username] = data
                productivity[_username]['dates'] = {}

                user_commits = 0
                for commit in commits:

                    commit_date_str = str(str(commit.created_at)[0:10])

                    if commit_date_str not in _dates:
                        _dates.append(commit_date_str)

                    if _username in str(commit.committer_email):
                        user_commits += 1

                        if commit_date_str not in productivity[_username]['dates']:
                            new_date1 = {commit_date_str: 1}
                            productivity[_username]['dates'].update(new_date1)
                        else:
                            old_value = productivity[_username]['dates'][commit_date_str]
                            new_date = {commit_date_str: old_value + 1}
                            productivity[_username]['dates'].update(new_date)

                productivity[_username]['total'] = user_commits

        logger.info('********* productivity 2 ************')
        logger.info(_dates)
        logger.info(productivity)

        context = {'dates': _dates, 'productivity': productivity, 'project': gitlab_project_obj, 'start_date': start_date,
                   'end_date': end_date}

        # return render(request, 'admin/project_report_productivity.html', context)

        return render(request, 'admin/productivity.html', context)


