"""
Sample tests for UPI helpers and masking (no server required).
Run: python -m unittest discover -s tests -p "test_*.py"
"""
import unittest

from upi_service import validate_upi_id, mask_upi_id, build_upi_deep_link
from sms_otp import validate_indian_mobile, mask_mobile


class TestIndianMobile(unittest.TestCase):
    def test_normalize_ten_digit(self):
        ok, e164, err = validate_indian_mobile("9876543210")
        self.assertTrue(ok)
        self.assertEqual(e164, "+919876543210")
        self.assertIsNone(err)

    def test_normalize_plus91(self):
        ok, e164, _ = validate_indian_mobile("+91 98765 43210")
        self.assertTrue(ok)
        self.assertEqual(e164, "+919876543210")

    def test_mask_mobile(self):
        self.assertTrue(mask_mobile("+919876543210").endswith("3210"))


class TestUpiValidation(unittest.TestCase):
    def test_valid_vpa(self):
        ok, err = validate_upi_id("user.name@okicici")
        self.assertTrue(ok)
        self.assertIsNone(err)

    def test_invalid_vpa(self):
        ok, err = validate_upi_id("bad")
        self.assertFalse(ok)
        self.assertIsNotNone(err)

    def test_mask(self):
        self.assertIn("***", mask_upi_id("naman@upi"))
        self.assertTrue(mask_upi_id("naman@upi").endswith("@upi"))


class TestDeepLink(unittest.TestCase):
    def test_build_uri(self):
        uri = build_upi_deep_link("recv@upi", "Cafe", 100.5, "INR", "coffee")
        self.assertTrue(uri.startswith("upi://pay?"))
        self.assertIn("pa=recv%40upi", uri)
        self.assertIn("am=100.50", uri)
        self.assertIn("cu=INR", uri)

    def test_collect_uri_no_fixed_amount(self):
        uri = build_upi_deep_link("you@spft", "Me", None, "INR", "Collect")
        self.assertTrue(uri.startswith("upi://pay?"))
        self.assertIn("pa=you%40spft", uri)
        self.assertNotIn("am=", uri)
        self.assertIn("cu=INR", uri)


if __name__ == "__main__":
    unittest.main()
