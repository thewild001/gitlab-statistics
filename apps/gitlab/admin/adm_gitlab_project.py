from admin_object_actions.admin import ModelAdminObjectActionsMixin

from django.contrib import admin, messages
from django.shortcuts import render
from django.urls import path, include, reverse

from apps.core.base.admin import BaseAdmin 
from apps.gitlab.models import GitlabProjectModel

import datetime
import gitlab
from django.conf import settings

from import_export.admin import ExportActionMixin
import logging

logger = logging.getLogger(__name__)

@admin.register(GitlabProjectModel)
class GitlabProjectModelAdmin(ExportActionMixin, ModelAdminObjectActionsMixin, BaseAdmin):
    search_fields = ('gitlab_project_id', 'name', )
    actions = ["uppercase", "lowercase",  "toolfunc"]
    fields = ['name', 'gitlab_project_id', 'display_object_actions_detail']
    list_display = ['name', 'gitlab_project_id', 'create_date', 'update_date', 'display_object_actions_list']
    list_filter = ('name', )
    readonly_fields = (
        'id',
        'display_object_actions_detail',
    )

    @admin.action(description='Make selected item uppercase')
    def uppercase(self, request, queryset):
        for obj in queryset:
            obj.name = obj.name.upper()
            obj.save()
            messages.success(request, "Successfully made uppercase!")

    @admin.action(description='Make selected item lowercase')
    def lowercase(self, request, queryset):
        for obj in queryset:
            obj.name = obj.name.lower()
            obj.save()
            messages.success(request, "Successfully made lowercase!")

    # class Media:
    #    js = ['core/bootstrap/js/bootstrap-v5.1.3.bundle.min.js']
    #    css = ['core/bootstrap/css/bootstrap-v5.1.3.min.css']

    def display_object_actions_list(self, obj=None):
        return self.display_object_actions(obj, list_only=True)

    display_object_actions_list.short_description = 'Actions'

    def display_object_actions_detail(self, obj=None):
        return self.display_object_actions(obj, detail_only=True)

    display_object_actions_detail.short_description = 'Actions'

    object_actions = [
        # {
        #     'slug': 'upper',
        #     'verbose_name': 'upper',
        #     'verbose_name_past': 'upper',
        #     #'form_class': MyActionForm,
        #     'fields': ('id',),
        #     'form_method': 'GET',
        #     'function': 'upper',
        #     'readonly_fields': ('id',),
        #     'permission': 'view',
        # },
        {
            'slug': 'reports',
            #'verbose_name': 'Reports',
            'verbose_name_past': 'visualized',
            'form_method': 'GET',
            #'function': 'reports',
            'view': 'my_view',
            'permission': 'view',
        },
    ]

    def my_view(self, request, **kwargs):
        object_id = kwargs.get('object_id')
        obj = GitlabProjectModel.objects.get(id=object_id)

        # Configurar el cliente de la API de GitLab
        TOKEN_DE_ACCESO = settings.GITLAB_TOKEN  # desde variable de entorno GITLAB_TOKEN

        gl = gitlab.Gitlab(settings.GITLAB_URL, private_token=TOKEN_DE_ACCESO)

        # Configurar el proyecto y el rango de fechas para el reporte de productividad
        project_id = obj.gitlab_project_id

        # Obtener los usuarios del proyecto
        project = gl.projects.get(project_id)
        users = project.members.list(get_all=True, all=True)
        branches = project.branches.list(get_all=True, all=True)

        logger.info('*********** users **************')
        logger.info(users)

        project_branches = []
        for branch in branches:
            branch_data = {
                'name': branch.name,
                'merged': branch.merged,
                'protected': branch.protected,
                'developers_can_push': branch.developers_can_push,
                'developers_can_merge': branch.developers_can_merge,
                'can_push': branch.can_push,
                'web_url': branch.web_url,
                'title': branch.commit['title'],
                'message': branch.commit['message'],
                'committer_name': branch.commit['committer_name'],
                'committer_email': branch.commit['committer_email'],
                'committed_date': branch.commit['committed_date'],
                'commit_id': branch.commit['id'],
                'commit_short_id': branch.commit['short_id'],
                'created_at': branch.commit['created_at']
            }
            project_branches.append(branch_data)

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

        hace5dias = now - datetime.timedelta(days=5)
        hace7dias = now - datetime.timedelta(days=7)
        hace15dias = now - datetime.timedelta(days=15)
        hace30dias = now - datetime.timedelta(days=30)

        dev_roles = {
            30: 'DEVELOPER',
            40: 'MAINTAINER',
            50: 'OWNER',
        }

        # Inicializa el diccionario para almacenar los datos de productividad de cada usuario
        productivity = {}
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
                                               since=hace30dias.isoformat(),
                                               until=now.isoformat())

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

        context = {'dates': _dates,'productivity': productivity, 'project': obj, 'project_members': project_members, 'project_branches': project_branches}

        return render(request, 'admin/project_report.html', context)


    def upper(self, obj=None, form=None):
        obj.name = obj.name.upper()
        obj.save()
        pass

    def reports(self, obj=None, form=None):
        pass





