from __future__ import absolute_import

import os
from datetime import timedelta

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")

app = Celery("project")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.timezone = os.getenv("TIME_ZONE", "America/Havana")

# Run a bounded reconciliation periodically as a safety net for missed webhooks.
# GitLab webhooks enqueue the same task for lower latency.
if os.getenv("GITLAB_GROUP_ID"):
    app.conf.beat_schedule = {
        "gitlab-group-reconciliation": {
            "task": "apps.gitlab.tasks.sync_gitlab_group",
            "schedule": timedelta(
                seconds=max(60, int(os.getenv("GITLAB_SYNC_INTERVAL_SECONDS", "300")))
            ),
        }
    }
