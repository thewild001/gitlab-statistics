from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from apps.gitlab.models import Department, Team
from apps.gitlab.services.contribution_analytics import (
    compare_contributors,
    compare_teams,
    contribution_timeline,
)


class ContributionAnalyticsTests(TestCase):
    def setUp(self):
        self.until = timezone.now() + timedelta(days=1)
        self.since = self.until - timedelta(days=7)

    def test_contributor_comparison_reports_empty_and_unresolved_totals(self):
        result = compare_contributors(since=self.since, until=self.until)

        self.assertEqual(result["contributors"], [])
        self.assertEqual(result["unresolved_commit_count"], 0)
        self.assertEqual(result["total_commit_count"], 0)

    def test_team_comparison_includes_active_teams_with_zero_activity(self):
        department = Department.objects.create(name="Engineering", slug="engineering")
        team = Team.objects.create(
            department=department,
            name="Platform",
            slug="platform",
        )

        result = compare_teams(since=self.since, until=self.until)

        self.assertEqual(len(result["teams"]), 1)
        self.assertEqual(result["teams"][0]["id"], team.id)
        self.assertEqual(result["teams"][0]["commit_count"], 0)
        self.assertEqual(result["teams"][0]["contributor_count"], 0)
        self.assertEqual(result["teams"][0]["project_count"], 0)
        self.assertEqual(result["unresolved_commit_count"], 0)


from django.contrib.auth import get_user_model
from django.urls import reverse


class ContributionReportsViewTests(TestCase):
    def test_reports_page_renders_default_period_and_comparison_sections(self):
        user = get_user_model().objects.create_user(
            username="report-reader",
            password="test-password",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("gitlab:workspace_reports"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Comparativa entre equipos")
        self.assertContains(response, "Comparativa entre contribuidores")
        self.assertContains(response, 'name="since"')
        self.assertContains(response, 'name="until"')

    def test_reports_page_falls_back_when_date_range_is_invalid(self):
        user = get_user_model().objects.create_user(
            username="report-reader-invalid",
            password="test-password",
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("gitlab:workspace_reports"),
            {"since": "not-a-date", "until": "2026-11-01"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Comparativa entre contribuidores")



class ContributionTimelineTests(TestCase):
    def setUp(self):
        self.until = timezone.now() + timedelta(days=1)
        self.since = self.until - timedelta(days=30)

    def test_empty_weekly_and_monthly_timeline(self):
        self.assertEqual(
            contribution_timeline(since=self.since, until=self.until, interval="week"),
            [],
        )
        self.assertEqual(
            contribution_timeline(since=self.since, until=self.until, interval="month"),
            [],
        )

    def test_invalid_timeline_interval_is_rejected(self):
        with self.assertRaisesMessage(ValueError, "interval must be 'week' or 'month'"):
            contribution_timeline(since=self.since, until=self.until, interval="day")
