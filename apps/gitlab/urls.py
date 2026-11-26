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
from apps.gitlab.webhooks import gitlab_webhook
from django.contrib.staticfiles.urls import static, staticfiles_urlpatterns
from django.views.generic import TemplateView

app_name='gitlab'

urlpatterns = [
    path('webhooks/gitlab/', gitlab_webhook, name='webhook'),
    
    # path('reports/', views.productivity_report, name="reports"),
    path('index/', views.index, name="gitlab_index"),
    path('project_details/<uuid:id>/', views.project_details, name="project_details"),
    path('project_details_by_filter/', views.project_details_by_filter, name="project_details_by_filter"),


    


    


    
]


