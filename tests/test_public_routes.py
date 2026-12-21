"""
Public routes: feedback, support, about, download (Flask test client).
Run: python -m unittest discover -s tests -p "test_*.py"
"""
import unittest

import app as spft_app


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


if __name__ == "__main__":
    unittest.main()
