from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from apps.gitlab.models import Department, Team
from apps.gitlab.services.contribution_analytics import (
    compare_contributors,
    compare_teams,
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
