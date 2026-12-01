"""Regression tests for production security configuration and ASGI app setup."""

import os
import unittest
from unittest.mock import patch

from backend.app.api.auth import (
    _DEV_DEFAULT_ADMIN_TOKEN,
    _DEV_DEFAULT_DEMO_SESSION_TOKEN,
    verify_startup_security_config,
)


class TestProductionConfig(unittest.TestCase):
    def test_production_rejects_short_admin_token(self):
        with patch.dict(
            os.environ,
            {
                "APP_ENV": "production",
                "ADMIN_TOKEN": "too-short",
                "DEMO_SESSION_TOKEN": "custom-prod-session-token-1234567890",
            },
        ):
            with self.assertRaises(RuntimeError):
                verify_startup_security_config()

    def test_production_rejects_default_admin_token(self):
        with patch.dict(
            os.environ,
            {
                "APP_ENV": "production",
                "ADMIN_TOKEN": _DEV_DEFAULT_ADMIN_TOKEN,
                "DEMO_SESSION_TOKEN": "custom-prod-session-token-1234567890",
            },
        ):
            with self.assertRaises(RuntimeError):
                verify_startup_security_config()

    def test_production_rejects_default_demo_session_token(self):
        with patch.dict(
            os.environ,
            {
                "APP_ENV": "production",
                "ADMIN_TOKEN": "prod-strong-random-admin-token-min-32-chars-ok",
                "DEMO_SESSION_TOKEN": _DEV_DEFAULT_DEMO_SESSION_TOKEN,
            },
        ):
            with self.assertRaises(RuntimeError):
                verify_startup_security_config()

    def test_production_accepts_strong_custom_tokens(self):
        with patch.dict(
            os.environ,
            {
                "APP_ENV": "production",
                "ADMIN_TOKEN": "prod-strong-random-admin-token-min-32-chars-ok",
                "DEMO_SESSION_TOKEN": "prod-strong-random-session-token-123456",
            },
        ):
            verify_startup_security_config()

    def test_development_allows_default_tokens(self):
        with patch.dict(os.environ, {"APP_ENV": "development"}):
            verify_startup_security_config()


if __name__ == "__main__":
    unittest.main()
