from unittest.mock import patch

from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from apps.gitlab.services.commit_ingestion import _datetime, _email_fingerprint


class ContributionIngestionUtilityTests(SimpleTestCase):
    @override_settings(SECRET_KEY="test-secret")
    def test_email_fingerprint_is_normalized_and_not_plaintext(self):
        first = _email_fingerprint(" Developer@Example.com ")
        second = _email_fingerprint("developer@example.com")
        self.assertEqual(first, second)
        self.assertEqual(len(first), 64)
        self.assertNotIn("@", first)

    def test_empty_email_has_no_fingerprint(self):
        self.assertEqual(_email_fingerprint(""), "")

    def test_datetime_parses_timezone_aware_gitlab_value(self):
        value = _datetime("2026-11-26T12:30:00Z")
        self.assertIsNotNone(value)
        self.assertIsNotNone(value.utcoffset())

    def test_invalid_datetime_returns_none(self):
        self.assertIsNone(_datetime("not-a-date"))



from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.gitlab.models import (
    GitLabAuthorIdentityMapping,
    GitLabCommitRecord,
    GitLabUserRecord,
    GitlabProjectModel,
)
from apps.gitlab.services.commit_ingestion import apply_author_identity_mappings


class VerifiedAuthorMappingTests(TestCase):
    @override_settings(SECRET_KEY="test-secret", GITLAB_AUTHOR_HASH_KEY="stable-test-key")
    def test_verified_mapping_is_applied_to_previously_ingested_commits(self):
        gitlab_user = GitLabUserRecord.objects.create(
            external_id=1234,
            username="developer",
            name="Developer",
        )
        project = GitlabProjectModel.objects.create(
            name="API",
            gitlab_project_id="98765",
        )
        fingerprint = _email_fingerprint("developer@example.com")
        commit = GitLabCommitRecord.objects.create(
            project=project,
            sha="a" * 40,
            author_name="Developer",
            author_email_hash=fingerprint,
        )
        verifier = get_user_model().objects.create_user(username="reviewer")
        GitLabAuthorIdentityMapping.objects.create(
            email_fingerprint=fingerprint,
            gitlab_user=gitlab_user,
            verified_by=verifier,
        )

        self.assertEqual(apply_author_identity_mappings(), 1)
        commit.refresh_from_db()
        self.assertEqual(commit.gitlab_user_id, gitlab_user.id)
