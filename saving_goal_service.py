"""
Monthly saving goal: net saved = income − expenses over [start_date, end_date] (completed txns only).
"""
from __future__ import annotations

from datetime import date
from typing import Any, Optional

from sqlalchemy.orm import Session, joinedload

from models import SavingGoal, Transaction, TransactionStatus


def transaction_counts_toward_income_totals(t: Transaction) -> bool:
    if not t or not t.category or t.category.type != "income":
        return False
    if t.status != TransactionStatus.COMPLETED:
        return False
    if getattr(t, "payment_method", None) == "upi":
        st = getattr(t, "upi_payment_status", None)
        if st in ("failed", "pending"):
            return False
    return True


def transaction_counts_toward_expense_totals(t: Transaction) -> bool:
    if not t or not t.category or t.category.type != "expense":
        return False
    if t.status != TransactionStatus.COMPLETED:
        return False
    if getattr(t, "payment_method", None) == "upi":
        st = getattr(t, "upi_payment_status", None)
        if st == "failed":
            return False
        if st == "pending":
            return False
    return True


def compute_net_saved_amount(
    db: Session, user_id: int, start_d: date, end_d: date
) -> float:
    txns = (
        db.query(Transaction)
        .options(joinedload(Transaction.category))
        .filter(
            Transaction.user_id == user_id,
            Transaction.date >= start_d,
            Transaction.date <= end_d,
        )
        .all()
    )
    income = sum(t.amount or 0 for t in txns if transaction_counts_toward_income_totals(t))
    expense = sum(t.amount or 0 for t in txns if transaction_counts_toward_expense_totals(t))
    return max(0.0, float(income - expense))


def refresh_saving_goal(db: Session, goal: SavingGoal) -> SavingGoal:
    goal.saved_amount = compute_net_saved_amount(
        db, goal.user_id, goal.start_date, goal.end_date
    )
    if goal.status == "active" and goal.saved_amount >= goal.target_amount:
        goal.status = "completed"
    db.add(goal)
    return goal


def refresh_active_goals_for_user(db: Session, user_id: int) -> None:
    goals = (
        db.query(SavingGoal)
        .filter(SavingGoal.user_id == user_id, SavingGoal.status == "active")
        .all()
    )
    for g in goals:
        refresh_saving_goal(db, g)


def get_active_goal(db: Session, user_id: int) -> Optional[SavingGoal]:
    return (
        db.query(SavingGoal)
        .filter(SavingGoal.user_id == user_id, SavingGoal.status == "active")
        .order_by(SavingGoal.id.desc())
        .first()
    )


def progress_pct(saved: float, target: float) -> float:
    if not target or target <= 0:
        return 0.0
    return max(0.0, min(100.0, round(100.0 * saved / target, 1)))


def pace_state_simple(
    saved: float, target: float, today: date, start_d: date, end_d: date
) -> str:
    """on_track | moderate | behind (linear expectation over period)."""
    if not target or target <= 0:
        return "moderate"
    if saved >= target:
        return "on_track"
    period = max(1, (end_d - start_d).days + 1)
    elapsed = max(1, (today - start_d).days + 1)
    if today < start_d:
        return "on_track"
    expected = target * min(1.0, elapsed / period)
    if saved + 1e-6 >= expected * 0.92:
        return "on_track"
    if saved + 1e-6 >= expected * 0.75:
        return "moderate"
    return "behind"


def reminder_payload(goal: SavingGoal, today: date) -> Optional[dict[str, Any]]:
    if goal.status != "active" or goal.saved_amount >= goal.target_amount:
        return None
    days_left = (goal.end_date - today).days
    if days_left > 3 or days_left < 0:
        return None
    remaining = max(0.0, goal.target_amount - goal.saved_amount)
    return {
        "show": True,
        "days_left": days_left,
        "remaining": remaining,
        "end_iso": goal.end_date.isoformat(),
        "end_pretty": goal.end_date.strftime("%d %B %Y"),
    }


def suggestion_daily(
    saved: float, target: float, today: date, end_d: date
) -> Optional[int]:
    if saved >= target:
        return None
    span = (end_d - today).days + 1
    if span <= 0:
        return None
    need = target - saved
    daily = need / span
    return max(50, int(round(daily / 50) * 50)) if need > 0 else None


def serialize_goal_for_api(db: Session, goal: SavingGoal, today: date) -> dict[str, Any]:
    refresh_saving_goal(db, goal)
    db.flush()
    saved = float(goal.saved_amount or 0)
    target = float(goal.target_amount or 0)
    pct = progress_pct(saved, target)
    pace = pace_state_simple(saved, target, today, goal.start_date, goal.end_date)
    rem = reminder_payload(goal, today)
    sug = suggestion_daily(saved, target, today, goal.end_date)
    completed = goal.status == "completed" or saved >= target
    return {
        "ok": True,
        "has_goal": True,
        "goal_id": goal.id,
        "status": goal.status,
        "target_amount": target,
        "saved_amount": saved,
        "progress_pct": pct,
        "pace_state": pace,
        "start_date": goal.start_date.isoformat(),
        "end_date": goal.end_date.isoformat(),
        "reminder": rem,
        "suggestion_daily": sug,
        "completed": completed,
        "celebration": completed,
    }
