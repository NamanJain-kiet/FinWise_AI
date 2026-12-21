"""Permanent account deletion from profile."""
from __future__ import annotations

import unittest
import uuid

import app as spft_app
from app import db_session
from db_utils import db_safe_session
from models import AccountType, User
from werkzeug.security import generate_password_hash


class TestDeleteAccount(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = spft_app.app
        cls.app.config["TESTING"] = True

    def tearDown(self):
        with db_safe_session():
            from models import Transaction

            for u in (
                db_session.query(User)
                .filter(User.email.like("%_delact_%@test.local"))
                .all()
            ):
                db_session.query(Transaction).filter_by(user_id=u.id).delete(
                    synchronize_session=False
                )
                db_session.delete(u)

    def test_delete_account_wrong_password_keeps_user(self):
        suf = uuid.uuid4().hex[:10]
        with db_safe_session():
            u = User(
                email=f"p_delact_{suf}@test.local",
                password_hash=generate_password_hash("correctpass8"),
                full_name="Del User",
                account_type=AccountType.PARENT,
            )
            db_session.add(u)
            db_session.commit()
            uid = u.id
        with self.app.test_client() as c:
            with c.session_transaction() as s:
                s["user_id"] = uid
            rv = c.post(
                "/profile/delete-account",
                data={
                    "delete_account_password": "wrong",
                    "delete_account_confirm": "1",
                },
            )
        self.assertEqual(rv.status_code, 302)
        with db_safe_session():
            row = db_session.query(User).filter_by(id=uid).first()
        self.assertIsNotNone(row)

    def test_delete_account_removes_user(self):
        suf = uuid.uuid4().hex[:10]
        with db_safe_session():
            u = User(
                email=f"d_delact_{suf}@test.local",
                password_hash=generate_password_hash("okpassword8"),
                full_name="Gone User",
                account_type=AccountType.INDIVIDUAL,
            )
            db_session.add(u)
            db_session.commit()
            uid = u.id
        with self.app.test_client() as c:
            with c.session_transaction() as s:
                s["user_id"] = uid
            rv = c.post(
                "/profile/delete-account",
                data={
                    "delete_account_password": "okpassword8",
                    "delete_account_confirm": "1",
                },
            )
        self.assertEqual(rv.status_code, 302)
        self.assertEqual(rv.location, "/login")
        with db_safe_session():
            row = db_session.query(User).filter_by(id=uid).first()
        self.assertIsNone(row)

    def test_delete_parent_unlinks_children(self):
        suf = uuid.uuid4().hex[:10]
        with db_safe_session():
            par = User(
                email=f"par_delact_{suf}@test.local",
                password_hash=generate_password_hash("parentpass8"),
                full_name="Par",
                account_type=AccountType.PARENT,
            )
            db_session.add(par)
            db_session.commit()
            ch = User(
                email=f"ch_delact_{suf}@test.local",
                password_hash=generate_password_hash("childpass8"),
                full_name="Ch",
                account_type=AccountType.CHILD,
                parent_id=par.id,
            )
            db_session.add(ch)
            db_session.commit()
            pid, cid = par.id, ch.id
        with self.app.test_client() as c:
            with c.session_transaction() as s:
                s["user_id"] = pid
            rv = c.post(
                "/profile/delete-account",
                data={
                    "delete_account_password": "parentpass8",
                    "delete_account_confirm": "1",
                },
            )
        self.assertEqual(rv.status_code, 302)
        with db_safe_session():
            self.assertIsNone(db_session.query(User).filter_by(id=pid).first())
            ch2 = db_session.query(User).filter_by(id=cid).first()
        self.assertIsNotNone(ch2)
        self.assertIsNone(ch2.parent_id)


if __name__ == "__main__":
    unittest.main()
