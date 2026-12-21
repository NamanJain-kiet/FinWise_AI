"""Saving goal helpers: progress, reminders, pace (no DB required)."""
from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from saving_goal_service import (  # noqa: E402
    progress_pct,
    pace_state_simple,
    reminder_payload,
    suggestion_daily,
)


class SavingGoalLogicTests(unittest.TestCase):
    def test_progress_pct(self):
        self.assertEqual(progress_pct(0, 10000), 0.0)
        self.assertEqual(progress_pct(5000, 10000), 50.0)
        self.assertEqual(progress_pct(12000, 10000), 100.0)

    def test_reminder_last_three_days(self):
        g = MagicMock()
        g.status = "active"
        g.saved_amount = 1000.0
        g.target_amount = 5000.0
        g.end_date = date(2026, 4, 30)
        self.assertIsNotNone(reminder_payload(g, date(2026, 4, 28)))
        self.assertIsNotNone(reminder_payload(g, date(2026, 4, 30)))
        self.assertIsNone(reminder_payload(g, date(2026, 4, 24)))
        self.assertIsNone(reminder_payload(g, date(2026, 5, 1)))

    def test_reminder_not_when_target_met(self):
        g = MagicMock()
        g.status = "active"
        g.saved_amount = 6000.0
        g.target_amount = 5000.0
        g.end_date = date(2026, 4, 30)
        self.assertIsNone(reminder_payload(g, date(2026, 4, 29)))

    def test_suggestion_daily(self):
        self.assertIsNone(suggestion_daily(100, 100, date(2026, 4, 1), date(2026, 4, 10)))
        s = suggestion_daily(0, 3000, date(2026, 4, 1), date(2026, 4, 10))
        self.assertIsNotNone(s)
        self.assertGreaterEqual(s, 50)

    def test_pace_state_mid_period(self):
        self.assertEqual(
            pace_state_simple(5200, 10000, date(2026, 4, 15), date(2026, 4, 1), date(2026, 4, 30)),
            "on_track",
        )


if __name__ == "__main__":
    unittest.main()
