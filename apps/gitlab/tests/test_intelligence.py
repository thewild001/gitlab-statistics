import json
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.db import IntegrityError, transaction
from django.urls import reverse

from apps.gitlab.models import (
    Department,
    GitLabWebhookEvent,
    GitLabUserRecord,
    Team,
    TeamMember,
)


class OrganizationModelTests(TestCase):
    def test_team_slug_is_unique_within_department(self):
        department = Department.objects.create(name="Engineering", slug="engineering")
        Team.objects.create(department=department, name="Platform", slug="platform")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Team.objects.create(department=department, name="Platform 2", slug="platform")

    def test_team_member_is_unique_for_team_and_gitlab_identity(self):
        department = Department.objects.create(name="Engineering", slug="engineering")
        team = Team.objects.create(department=department, name="Platform", slug="platform")
        gitlab_user = GitLabUserRecord.objects.create(
            external_id=1001, username="dev", name="Developer"
        )
        TeamMember.objects.create(team=team, gitlab_user=gitlab_user)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                TeamMember.objects.create(team=team, gitlab_user=gitlab_user)


@override_settings(GITLAB_WEBHOOK_TOKEN="test-secret")
class GitLabWebhookTests(TestCase):
    def test_rejects_invalid_token(self):
        response = self.client.post(
            reverse("gitlab:webhook"),
            data=json.dumps({"object_kind": "push"}),
            content_type="application/json",
            HTTP_X_GITLAB_TOKEN="wrong",
        )
        self.assertEqual(response.status_code, 403)

    @patch("apps.gitlab.webhooks.process_gitlab_webhook_event.delay")
    def test_persists_and_queues_event_once(self, enqueue):
        response = self.client.post(
            reverse("gitlab:webhook"),
            data=json.dumps({"project": {"id": 42}, "user": {"id": 7}}),
            content_type="application/json",
            HTTP_X_GITLAB_TOKEN="test-secret",
            HTTP_X_GITLAB_EVENT="Push Hook",
            HTTP_X_GITLAB_EVENT_UUID="delivery-123",
        )
        self.assertEqual(response.status_code, 202)
        self.assertEqual(GitLabWebhookEvent.objects.count(), 1)
        enqueue.assert_called_once()

        duplicate = self.client.post(
            reverse("gitlab:webhook"),
            data=json.dumps({"project": {"id": 42}, "user": {"id": 7}}),
            content_type="application/json",
            HTTP_X_GITLAB_TOKEN="test-secret",
            HTTP_X_GITLAB_EVENT="Push Hook",
            HTTP_X_GITLAB_EVENT_UUID="delivery-123",
        )
        self.assertEqual(duplicate.status_code, 202)
        self.assertEqual(GitLabWebhookEvent.objects.count(), 1)
        enqueue.assert_called_once()
