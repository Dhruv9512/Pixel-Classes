from unittest.mock import patch

from django.test import SimpleTestCase, override_settings
from rest_framework.test import APIRequestFactory

from core.views import ExpiredCleanupView


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "pixel-test"}},
    EXPIRY_CLEANUP_TOKEN="test-cleanup-token",
)
class ExpiredCleanupViewTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.view = ExpiredCleanupView.as_view()

    @patch("core.views.call_command")
    def test_missing_token_cannot_run_cleanup(self, call_command):
        response = self.view(self.factory.get("/api/core/expiry-cleanup/"))

        self.assertEqual(response.status_code, 403)
        call_command.assert_not_called()

    @patch("core.views.call_command")
    def test_valid_token_runs_cleanup(self, call_command):
        request = self.factory.get("/api/core/expiry-cleanup/", HTTP_X_CLEANUP_TOKEN="test-cleanup-token")
        response = self.view(request)

        self.assertEqual(response.status_code, 200)
        call_command.assert_called_once_with("flushexpiredtokens")

    @override_settings(EXPIRY_CLEANUP_TOKEN="")
    @patch("core.views.call_command")
    def test_unconfigured_token_cannot_run_cleanup(self, call_command):
        request = self.factory.get("/api/core/expiry-cleanup/", HTTP_X_CLEANUP_TOKEN="test-cleanup-token")
        response = self.view(request)

        self.assertEqual(response.status_code, 403)
        call_command.assert_not_called()
