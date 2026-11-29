from __future__ import absolute_import

import os
from datetime import timedelta

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")

app = Celery("project")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.timezone = os.getenv("TIME_ZONE", "America/Havana")

if os.getenv("GITLAB_GROUP_ID"):
    interval = max(60, int(os.getenv("GITLAB_SYNC_INTERVAL_SECONDS", "300")))
    contribution_interval = max(300, int(os.getenv("GITLAB_CONTRIBUTION_SYNC_INTERVAL_SECONDS", "900")))
    app.conf.beat_schedule = {
        "gitlab-group-reconciliation": {
            "task": "apps.gitlab.tasks.sync_gitlab_group",
            "schedule": timedelta(seconds=interval),
        },
        "gitlab-contribution-ingestion": {
            "task": "apps.gitlab.tasks.sync_gitlab_contributions",
            "schedule": timedelta(seconds=contribution_interval),
        },
    }
