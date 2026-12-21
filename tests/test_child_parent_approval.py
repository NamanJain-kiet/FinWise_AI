"""Child UPI / manual threshold: ≥ ₹2000 requires parent approval (logic only)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models import AccountType, User  # noqa: E402


class ChildApprovalThresholdTests(unittest.TestCase):
    def test_child_upi_exactly_2000_requires_approval(self):
        from app import CHILD_SPENDING_LIMIT, child_needs_upi_parent_approval

        ch = MagicMock(spec=User)
        ch.account_type = AccountType.CHILD
        self.assertTrue(child_needs_upi_parent_approval(ch, float(CHILD_SPENDING_LIMIT)))

    def test_child_upi_1999_no_approval(self):
        from app import child_needs_upi_parent_approval

        ch = MagicMock(spec=User)
        ch.account_type = AccountType.CHILD
        self.assertFalse(child_needs_upi_parent_approval(ch, 1999.0))

    def test_parent_never_flagged(self):
        from app import child_needs_upi_parent_approval

        p = MagicMock(spec=User)
        p.account_type = AccountType.PARENT
        self.assertFalse(child_needs_upi_parent_approval(p, 50000.0))

    def test_manual_check_spending_matches(self):
        from app import CHILD_SPENDING_LIMIT, check_spending_limit

        ch = MagicMock(spec=User)
        ch.account_type = AccountType.CHILD
        ok, msg = check_spending_limit(ch, float(CHILD_SPENDING_LIMIT))
        self.assertFalse(ok)
        self.assertIsNotNone(msg)
        ok2, _ = check_spending_limit(ch, float(CHILD_SPENDING_LIMIT) - 1)
        self.assertTrue(ok2)


if __name__ == "__main__":
    unittest.main()
