"""Payment service / IFSC / simulated ledger helpers (no Flask server)."""

import unittest
from unittest.mock import MagicMock

from payment_service import PaymentService, validate_ifsc
from models import BankAccount, User, AccountType
from werkzeug.security import generate_password_hash


class TestIFSC(unittest.TestCase):
    def test_valid(self):
        ok, err = validate_ifsc("HDFC0001234")
        self.assertTrue(ok)
        self.assertIsNone(err)

    def test_invalid(self):
        ok, err = validate_ifsc("wrong")
        self.assertFalse(ok)
        self.assertIsNotNone(err)


class TestPaymentService(unittest.TestCase):
    def test_insufficient_balance(self):
        db = MagicMock()
        svc = PaymentService(db)
        bank = BankAccount(balance=10.0)
        ok, reason = svc.debit_credit(bank, 50.0, None)
        self.assertFalse(ok)
        self.assertEqual(reason, "insufficient")

    def test_debit_credit_ok(self):
        db = MagicMock()
        svc = PaymentService(db)
        sender = BankAccount(id=1, balance=100.0)
        receiver = BankAccount(id=2, balance=0.0)
        ok, reason = svc.debit_credit(sender, 40.0, receiver)
        self.assertTrue(ok)
        self.assertEqual(sender.balance, 60.0)
        self.assertEqual(receiver.balance, 40.0)

    def test_pin_verify(self):
        db = MagicMock()
        svc = PaymentService(db)
        u = User(
            email="pin@test.com",
            password_hash="x",
            account_type=AccountType.PARENT,
            upi_pin_hash=generate_password_hash("4242"),
        )
        self.assertTrue(svc.verify_user_pin(u, "4242"))
        self.assertFalse(svc.verify_user_pin(u, "1111"))


if __name__ == "__main__":
    unittest.main()
