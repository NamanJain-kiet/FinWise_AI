"""Account type extension: individual (18+) without changing parent/child semantics."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models import AccountType, User  # noqa: E402


class IndividualAccountTests(unittest.TestCase):
    def test_enum_includes_individual(self):
        self.assertEqual(AccountType.INDIVIDUAL.value, "individual")
        self.assertEqual(AccountType.PARENT.value, "parent")
        self.assertEqual(AccountType.CHILD.value, "child")

    def test_home_endpoint_mapping(self):
        from app import home_endpoint_for_user

        u_ind = MagicMock(spec=User)
        u_ind.account_type = AccountType.INDIVIDUAL
        self.assertEqual(home_endpoint_for_user(u_ind), "individual_dashboard")

        u_par = MagicMock(spec=User)
        u_par.account_type = AccountType.PARENT
        self.assertEqual(home_endpoint_for_user(u_par), "dashboard")

        u_ch = MagicMock(spec=User)
        u_ch.account_type = AccountType.CHILD
        self.assertEqual(home_endpoint_for_user(u_ch), "dashboard")


if __name__ == "__main__":
    unittest.main()
