import datetime
import gitlab
import json
import collections
import logging

logger = logging.getLogger(__name__)

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import path, include, reverse

from apps.gitlab.models import GitLabGroupRecord, GitLabSyncState, GitLabUserRecord, GitLabWebhookEvent, GitlabProjectModel


@login_required
def index(request):
    projects = GitlabProjectModel.objects.all().order_by("name")
    latest_sync = GitLabSyncState.objects.order_by("-updated_at").first()
    context = {
        "user": request.user,
        "projects": projects,
        "total_users": GitLabUserRecord.objects.count(),
        "total_events": GitLabWebhookEvent.objects.count(),
        "gitlab_group": GitLabGroupRecord.objects.order_by("full_path").first(),
        "latest_sync": latest_sync,
        "failed_events": GitLabWebhookEvent.objects.exclude(processing_error="").count(),
    }
    return render(request, "gitlab/index.html", context)

@login_required
def project_details(request, id):

    obj = GitlabProjectModel.objects.get(id=id)

    gl = gitlab.Gitlab(settings.GITLAB_URL, private_token=settings.GITLAB_TOKEN)

    # Configurar el proyecto y el rango de fechas para el reporte de productividad
    project_id = obj.gitlab_project_id

    # Obtener los usuarios del proyecto
    project = gl.projects.get(project_id)
    users = project.members.list(get_all=True, all=True)
    branches = project.branches.list(get_all=True, all=True)

    now = datetime.datetime.now()

    hace30dias = now - datetime.timedelta(days=30)

    #project_branches = []
    project_branches = [
        {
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
        for branch in branches
    ]

    # Mapea los roles del usuario (desarrolladores)
    ROLES_DEV = {
        30: 'DEVELOPER',
        40: 'MAINTAINER',
        50: 'OWNER',
    }

    ROLES = {
            10: 'GUEST',
            20: 'REPORTER',
            30: 'DEVELOPER',
            40: 'MAINTAINER',
            50: 'OWNER',
        }

    # Crea un diccionario de productividad por defecto utilizando defaultdict.
    productivity = collections.defaultdict(dict)
    unique_dates = set()

    # Obtiene los commits de los usuarios y los datos de productividad
    for user in users:
        username = str(user.username)
        if user.access_level in ROLES_DEV:
            commits = project.commits.list(
                get_all=True, all=True,
                author_username=username,
                since=hace30dias.isoformat(),
                until=now.isoformat())

            data = {
                'name': user.name.lower(),
                'username': username,
                'avatar_url': user.avatar_url,
                'web_url': user.web_url,
                'role': ROLES_DEV[user.access_level]
            }

            productivity[username] = data
            productivity[username]['dates'] = {}

            user_commits = 0
            for commit in commits:
                commit_date_str = str(str(commit.created_at)[0:10])

                if commit_date_str not in unique_dates:
                    unique_dates.add(commit_date_str)

                if username in str(commit.committer_email):
                    user_commits += 1

                    if commit_date_str not in productivity[username]['dates']:
                        productivity[username]['dates'][commit_date_str] = 1
                    else:
                        productivity[username]['dates'][commit_date_str] += 1

            productivity[username]['total'] = user_commits


    logger.info(productivity)

    projects = GitlabProjectModel.objects.all()

    # Crea un contexto para enviar los datos al template HTML
    context = {
        'dates': sorted(list(unique_dates)),
        'productivity': dict(productivity),
        'project': obj,
        'projects': projects,
        'project_branches': project_branches,
        'project_members': [
            {
                'id': user.id,
                'name': user.name.lower(),
                'username': user.username,
                'avatar_url': user.avatar_url,
                'web_url': user.web_url,
                'role': ROLES[user.access_level]
            }
            for user in users
        ]
        
    }

    return render(request, 'gitlab/project_details.html', context)



@login_required
def project_details_by_filter(request):

    if request.method == 'POST':

        data = json.loads(request.body)


        daterange = data["daterange"]
        proj_id = data["project"]
       
        from_date, to_date  = daterange.split(' - ')

        from_date = from_date.replace("/", "-" )
        to_date = to_date.replace("/", "-" )

        fecha_desde = datetime.datetime.strptime(from_date, '%d-%m-%Y')
        fecha_hasta = datetime.datetime.strptime(to_date, '%d-%m-%Y')

        obj = GitlabProjectModel.objects.get(id=proj_id)

        gl = gitlab.Gitlab(settings.GITLAB_URL, private_token=settings.GITLAB_TOKEN)

        # Configurar el proyecto y el rango de fechas para el reporte de productividad
        project_id = obj.gitlab_project_id

        # Obtener los usuarios del proyecto
        project = gl.projects.get(project_id)
        users = project.members.list(get_all=True, all=True)
        branches = project.branches.list(get_all=True, all=True)

        project_branches = [
            {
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
            for branch in branches
        ]

        ROLES = {
            10: 'GUEST',
            20: 'REPORTER',
            30: 'DEVELOPER',
            40: 'MAINTAINER',
            50: 'OWNER',
        }

        project_members = [
            {
                'id': user.id,
                'name': user.name.lower(),
                'username': user.username,
                # 'email': user.email,
                'avatar_url': user.avatar_url,
                'web_url': user.web_url,
                'state': user.state,
                'access_level': user.access_level,
                'role': ROLES[user.access_level]
            } 
            for user in users
        ]

        ROLES_DEV = {
            30: 'DEVELOPER',
            40: 'MAINTAINER',
            50: 'OWNER',
        }

        # Crea un diccionario de productividad por defecto utilizando defaultdict.
        productivity = collections.defaultdict(dict)
        unique_dates = set()
        for user in users:
            if user.access_level in ROLES_DEV:
                productivity[user.username] = {}

        _dates = []

        # Obtiene los commits de los usuarios y los datos de productividad
        for user in users:
            username = str(user.username)
            if user.access_level in ROLES_DEV:
                commits = project.commits.list(
                    get_all=True, all=True,
                    author_username=username,
                    since=fecha_desde,
                    until=fecha_hasta)

                data = {
                    'name': user.name.lower(),
                    'username': username,
                    'avatar_url': user.avatar_url,
                    'web_url': user.web_url,
                    'role': ROLES_DEV[user.access_level]
                }

                productivity[username] = data
                productivity[username]['dates'] = {}

                user_commits = 0
                for commit in commits:
                    commit_date_str = str(str(commit.created_at)[0:10])

                    if commit_date_str not in unique_dates:
                        unique_dates.add(commit_date_str)

                    if username in str(commit.committer_email):
                        user_commits += 1

                        if commit_date_str not in productivity[username]['dates']:
                            productivity[username]['dates'][commit_date_str] = 1
                        else:
                            productivity[username]['dates'][commit_date_str] += 1

                productivity[username]['total'] = user_commits

        logger.info(productivity)

        projects = GitlabProjectModel.objects.all()

        # Crea un contexto para enviar los datos al template HTML
        context = {
            'dates': sorted(list(unique_dates)),
            'productivity': dict(productivity),
            'project': obj,
            'project_branches': project_branches,
            'project_members': [
                {
                    'id': user.id,
                    'name': user.name.lower(),
                    'username': user.username,
                    'avatar_url': user.avatar_url,
                    'web_url': user.web_url,
                    'role': ROLES[user.access_level]
                }
                for user in users
            ]
            
        }


        return render(request, 'gitlab/project_details_by_filter.html', context)






