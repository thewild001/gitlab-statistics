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
