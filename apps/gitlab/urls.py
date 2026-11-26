"""finder URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from apps.gitlab import views
from apps.gitlab import workspace_views
from apps.gitlab.webhooks import gitlab_webhook
from django.contrib.staticfiles.urls import static, staticfiles_urlpatterns
from django.views.generic import TemplateView

app_name='gitlab'

urlpatterns = [
    path('webhooks/gitlab/', gitlab_webhook, name='webhook'),
    
    # path('reports/', views.productivity_report, name="reports"),
    path('index/', views.index, name="gitlab_index"),
    path('workspace/users/', workspace_views.workspace_users, name='workspace_users'),
    path('workspace/projects/', workspace_views.workspace_projects, name='workspace_projects'),
    path('workspace/activity/', workspace_views.workspace_activity, name='workspace_activity'),
    path('workspace/assignments/', workspace_views.workspace_assignments, name='workspace_assignments'),
    path('workspace/assignments/departments/create/', workspace_views.workspace_create_department, name='workspace_create_department'),
    path('workspace/assignments/teams/create/', workspace_views.workspace_create_team, name='workspace_create_team'),
    path('workspace/assignments/members/assign/', workspace_views.workspace_assign_member, name='workspace_assign_member'),
    path('workspace/assignments/projects/assign/', workspace_views.workspace_assign_project, name='workspace_assign_project'),
    path('workspace/assignments/projects/<uuid:assignment_id>/remove/', workspace_views.workspace_remove_project_assignment, name='workspace_remove_project_assignment'),
    path('workspace/assignments/members/<uuid:assignment_id>/remove/', workspace_views.workspace_remove_member, name='workspace_remove_member'),
    path('workspace/assignments/teams/<uuid:team_id>/deactivate/', workspace_views.workspace_deactivate_team, name='workspace_deactivate_team'),
    path('workspace/assignments/departments/<uuid:department_id>/deactivate/', workspace_views.workspace_deactivate_department, name='workspace_deactivate_department'),
    path('workspace/alerts/', workspace_views.workspace_alerts, name='workspace_alerts'),
    path('workspace/reports/', workspace_views.workspace_reports, name='workspace_reports'),
    path('workspace/settings/', workspace_views.workspace_settings, name='workspace_settings'),
    path('project_details/<uuid:id>/', views.project_details, name="project_details"),
    path('project_details_by_filter/', views.project_details_by_filter, name="project_details_by_filter"),


    


    


    
]


