"""
Public routes: feedback, support, about, download (Flask test client).
Run: python -m unittest discover -s tests -p "test_*.py"
"""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import app as spft_app
import config as spft_config
from database import _normalize_database_url


class TestPublicRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = spft_app.app
        cls.app.config["TESTING"] = True

    def setUp(self):
        self.client = self.app.test_client()

    def test_support_about_download_get(self):
        for path in ("/support", "/about", "/download"):
            rv = self.client.get(path)
            self.assertEqual(rv.status_code, 200, path)

    def test_feedback_get(self):
        rv = self.client.get("/feedback")
        self.assertEqual(rv.status_code, 200)

    def test_feedback_post_success_redirect(self):
        rv = self.client.post(
            "/feedback",
            data={
                "name": "Tester",
                "email": "tester@example.com",
                "rating": "5",
                "message": "Solid demo app.",
            },
            follow_redirects=True,
        )
        self.assertEqual(rv.status_code, 200)
        self.assertIn(b"Thank you for your feedback", rv.data)

    def test_feedback_post_validation(self):
        rv = self.client.post(
            "/feedback",
            data={
                "name": "",
                "email": "bad",
                "rating": "99",
                "message": "x",
            },
        )
        self.assertEqual(rv.status_code, 200)
        self.assertIn(b"alert", rv.data)


class TestVercelStartup(unittest.TestCase):
    def test_env_bootstrap_does_not_write_to_vercel_filesystem(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / ".env.example").write_text("SMS_PROVIDER=console\n")
            with (
                patch.object(spft_app, "VERCEL_RUNTIME", True),
                patch.object(spft_app, "__file__", str(root / "app.py")),
            ):
                spft_app._bootstrap_env_if_missing()

            self.assertFalse((root / ".env").exists())

    def test_vercel_requires_persistent_database_and_secrets(self):
        env = {
            "VERCEL": "1",
            "DATABASE_URL": "sqlite:///database.db",
            "SECRET_KEY": "production-secret",
            "ENCRYPTION_KEY": "fernet-key",
            "UPI_WEBHOOK_SECRET": "webhook-secret",
            "SPFT_ADMIN_PASSWORD": "admin-password",
        }
        with (
            patch.object(spft_config, "IS_VERCEL", True),
            patch.dict(os.environ, env, clear=True),
        ):
            with self.assertRaisesRegex(RuntimeError, "persistent external database"):
                spft_config._validate_vercel_environment()

    def test_vercel_reports_missing_required_variables(self):
        with (
            patch.object(spft_config, "IS_VERCEL", True),
            patch.dict(os.environ, {"VERCEL": "1"}, clear=True),
        ):
            with self.assertRaisesRegex(RuntimeError, "DATABASE_URL"):
                spft_config._validate_vercel_environment()

    def test_postgres_connection_strings_use_the_declared_driver(self):
        self.assertEqual(
            _normalize_database_url("postgres://user:pass@host/db"),
            "postgresql+psycopg://user:pass@host/db",
        )
        self.assertEqual(
            _normalize_database_url("postgresql://user:pass@host/db"),
            "postgresql+psycopg://user:pass@host/db",
        )
        self.assertEqual(
            _normalize_database_url("sqlite:////tmp/finwise.db"),
            "sqlite:////tmp/finwise.db",
        )


if __name__ == "__main__":
    unittest.main()
