"""Admin panel integration tests."""
from __future__ import annotations

import unittest
import uuid

import app as spft_app
from app import db_session
from db_utils import db_safe_session
from models import AccountType, Category, Transaction, User
from werkzeug.security import generate_password_hash


class TestAdminPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = spft_app.app
        cls.app.config["TESTING"] = True

    def tearDown(self):
        with db_safe_session():
            db_session.query(Transaction).filter(
                Transaction.description.like("admin_test_%")
            ).delete(synchronize_session=False)
            db_session.query(Category).filter(
                Category.name.like("Admin Test %")
            ).delete(synchronize_session=False)
            for u in db_session.query(User).filter(User.email.like("%_admtest_%@example.org")).all():
                db_session.delete(u)

    def _create_user(self, email: str, role: str = "user", account_type: AccountType = AccountType.INDIVIDUAL) -> int:
        with db_safe_session():
            u = User(
                email=email,
                password_hash=generate_password_hash("adminpass123"),
                full_name="Admin Test User",
                role=role,
                account_type=account_type,
            )
            db_session.add(u)
            db_session.commit()
            return int(u.id)

    def test_admin_login_works(self):
        suf = uuid.uuid4().hex[:8]
        admin_email = f"a_admtest_{suf}@example.org"
        self._create_user(admin_email, role="admin", account_type=AccountType.PARENT)
        with self.app.test_client() as c:
            rv = c.post(
                "/admin/login",
                data={"email": admin_email, "password": "adminpass123"},
                follow_redirects=False,
            )
            self.assertEqual(rv.status_code, 302)
            self.assertIn("/admin/dashboard", rv.location)

    def test_admin_routes_are_protected(self):
        with self.app.test_client() as c:
            rv = c.get("/admin/users", follow_redirects=False)
            self.assertEqual(rv.status_code, 302)
            self.assertIn("/admin/login", rv.location)

    def test_admin_users_and_transactions_visible(self):
        suf = uuid.uuid4().hex[:8]
        admin_email = f"b_admtest_{suf}@example.org"
        user_email = f"u_admtest_{suf}@example.org"
        admin_id = self._create_user(admin_email, role="admin", account_type=AccountType.PARENT)
        user_id = self._create_user(user_email, role="user", account_type=AccountType.INDIVIDUAL)
        with db_safe_session():
            cat = Category(name=f"Admin Test Expense {suf}", type="expense", user_id=user_id)
            db_session.add(cat)
            db_session.commit()
            txn = Transaction(
                user_id=user_id,
                category_id=cat.id,
                amount=456.78,
                description=f"admin_test_{suf}",
            )
            db_session.add(txn)
            db_session.commit()

        with self.app.test_client() as c:
            with c.session_transaction() as s:
                s["is_admin"] = True
                s["admin_user_id"] = admin_id

            users_page = c.get("/admin/users")
            tx_page = c.get("/admin/transactions")

            self.assertEqual(users_page.status_code, 200)
            self.assertIn(user_email.encode("utf-8"), users_page.data)
            self.assertEqual(tx_page.status_code, 200)
            self.assertIn(b"456.78", tx_page.data)


if __name__ == "__main__":
    unittest.main()
