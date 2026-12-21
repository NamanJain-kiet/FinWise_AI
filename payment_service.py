"""
Payment service layer — simulated UPI ledger, bank balance, and VPA resolution.

Designed for localhost demos without paid PSP APIs. Replace `PaymentService`
internals or add `RazorpayPaymentService` / `CashfreePaymentService` that
implement the same orchestration hooks when merchant credentials exist.
"""

from __future__ import annotations

import json
import pathlib
import re
import uuid
from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session
from werkzeug.security import check_password_hash

from models import BankAccount, Category, User
from upi_service import validate_upi_id

IFSC_PATTERN = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")

_INDIAN_BANKS_JSON = pathlib.Path(__file__).resolve().parent / "data" / "indian_banks.json"

_MINIMAL_BANKS_FALLBACK: List[Dict[str, Any]] = [
    {
        "code": "SBI",
        "label": "State Bank of India",
        "category": "Public Sector Bank",
        "color": "#224B96",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/8/81/State_Bank_of_India_Logo.svg",
        "logo_backup": "https://t3.gstatic.com/faviconV2?client=SOCIAL&type=FAVICON&fallback_opts=TYPE,SIZE,URL&url=https%3A%2F%2Fsbi.co.in&size=256",
    },
    {
        "code": "HDFC",
        "label": "HDFC Bank Ltd.",
        "category": "Private Sector Bank",
        "color": "#004C8F",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/2/2d/HDFC_Bank_Logo.svg",
        "logo_backup": "https://t3.gstatic.com/faviconV2?client=SOCIAL&type=FAVICON&fallback_opts=TYPE,SIZE,URL&url=https%3A%2F%2Fhdfcbank.com&size=256",
    },
    {
        "code": "ICICI",
        "label": "ICICI Bank Ltd.",
        "category": "Private Sector Bank",
        "color": "#F37A20",
        "logo": "https://upload.wikimedia.org/wikipedia/commons/1/1d/ICICI_Bank_Logo.svg",
        "logo_backup": "https://t3.gstatic.com/faviconV2?client=SOCIAL&type=FAVICON&fallback_opts=TYPE,SIZE,URL&url=https%3A%2F%2Ficicibank.com&size=256",
    },
]


def load_indian_banks_ui() -> List[Dict[str, Any]]:
    try:
        data = json.loads(_INDIAN_BANKS_JSON.read_text(encoding="utf-8"))
        if isinstance(data, list) and len(data) > 0:
            return data
    except Exception:
        pass
    return list(_MINIMAL_BANKS_FALLBACK)


INDIAN_BANKS_UI = load_indian_banks_ui()

BANK_UI_SECTION_ORDER = [
    "Public Sector Bank",
    "Private Sector Bank",
    "Local Area Bank",
    "Small Finance Bank",
    "Payments Bank",
    "Regional Rural Bank",
    "Foreign Bank",
]


def indian_bank_form_sections() -> List[Dict[str, Any]]:
    """Grouped banks for the Add Bank screen (RBI-style order)."""
    buckets: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in INDIAN_BANKS_UI:
        buckets[row.get("category") or "Other"].append(row)
    for key in buckets:
        buckets[key].sort(key=lambda x: (x.get("label") or "").lower())
    sections: List[Dict[str, Any]] = []
    used: set[str] = set()
    for title in BANK_UI_SECTION_ORDER:
        if title in buckets and buckets[title]:
            sections.append({"title": title, "banks": buckets[title]})
            used.add(title)
    for title in sorted(buckets.keys()):
        if title not in used and buckets[title]:
            sections.append({"title": title, "banks": buckets[title]})
    return sections


# Backward compatible (label, code) pairs for server-side resolution
INDIAN_BANKS_CHOICES: List[Tuple[str, str]] = [
    (b["label"], b["code"]) for b in INDIAN_BANKS_UI
]

SPFT_VPA_SUFFIX = "@spft"


def validate_ifsc(code: str) -> Tuple[bool, Optional[str]]:
    if not code:
        return False, "IFSC is required."
    c = code.strip().upper().replace(" ", "")
    if not IFSC_PATTERN.match(c):
        return False, "Invalid IFSC. Example: HDFC0001234."
    return True, None


def allocate_spft_vpa(db: Session, user_id: int, full_name: Optional[str], email: str) -> str:
    raw = (full_name or (email.split("@")[0] if email else None) or "user") or "user"
    base = re.sub(r"[^a-z0-9]", "", raw.lower())[:14]
    if len(base) < 3:
        base = f"u{user_id}"
    n = 0
    candidate = f"{base}{SPFT_VPA_SUFFIX}"
    while True:
        exists = (
            db.query(BankAccount)
            .filter(
                BankAccount.spft_upi_vpa.isnot(None),
                func.lower(BankAccount.spft_upi_vpa) == candidate.lower(),
            )
            .first()
        )
        if not exists:
            return candidate
        n += 1
        candidate = f"{base[: max(2, 12 - len(str(n)))]}{n}{SPFT_VPA_SUFFIX}"


def suggest_expense_category_for_upi(db: Session, user_id: int, note: str) -> Optional[Category]:
    text = (note or "").lower()
    hints = [
        (("food", "lunch", "dinner", "zomato", "swiggy", "cafe", "restaurant", "chai"), "Food"),
        (("fuel", "petrol", "diesel", "uber", "ola", "metro", "cab", "auto", "rapido"), "Transport"),
        (("amazon", "flipkart", "shopping", "mall", "myntra"), "Shopping"),
        (("bill", "electric", "wifi", "broadband", "recharge", "jio", "airtel"), "Bills"),
        (("movie", "netflix", "game", "spotify", "hotstar"), "Entertainment"),
    ]
    for keywords, cat_name in hints:
        if any(k in text for k in keywords):
            cat = (
                db.query(Category)
                .filter_by(user_id=user_id, name=cat_name, type="expense")
                .first()
            )
            if cat:
                return cat
    return None


class PaymentService:
    """Simulated NPCI-style UPI orchestration + internal @spft ledger."""

    provider_name = "spft_simulated"

    def __init__(self, db: Session):
        self.db = db

    def verify_upi(self, vpa: str) -> Tuple[bool, Optional[str]]:
        return validate_upi_id(vpa)

    def resolve_internal_payee_bank(self, vpa: str) -> Optional[BankAccount]:
        raw = (vpa or "").strip().lower()
        if not raw.endswith("@spft"):
            return None
        return (
            self.db.query(BankAccount)
            .filter(
                BankAccount.spft_upi_vpa.isnot(None),
                func.lower(BankAccount.spft_upi_vpa) == raw,
                BankAccount.is_active.is_(True),
            )
            .first()
        )

    def verify_user_pin(self, user: User, pin: str) -> bool:
        if not pin or len(pin) != 4 or not pin.isdigit():
            return False
        if not getattr(user, "upi_pin_hash", None):
            return False
        return check_password_hash(user.upi_pin_hash, pin)

    def check_balance(self, bank: BankAccount, amount: float) -> bool:
        return float(bank.balance or 0) >= float(amount)

    def debit_credit(
        self,
        sender_bank: BankAccount,
        amount: float,
        receiver_bank: Optional[BankAccount],
    ) -> Tuple[bool, str]:
        amt = float(amount)
        if amt <= 0:
            return False, "invalid_amount"
        if not self.check_balance(sender_bank, amt):
            return False, "insufficient"
        sender_bank.balance = float(sender_bank.balance or 0) - amt
        self.db.add(sender_bank)
        if receiver_bank and receiver_bank.id != sender_bank.id:
            receiver_bank.balance = float(receiver_bank.balance or 0) + amt
            self.db.add(receiver_bank)
        return True, "ok"

    def new_reference(self) -> str:
        return f"SPFT{uuid.uuid4().hex[:14].upper()}"


class RazorpayUpiPaymentService(PaymentService):
    """Placeholder: swap `process_payment` orchestration to Razorpay UPI Collect when keys exist."""

    provider_name = "razorpay_upi"

    def create_order(self, *args, **kwargs) -> dict:
        raise NotImplementedError("Configure RAZORPAY_KEY_ID / webhook secret, then implement order + verify.")


class CashfreeUpiPaymentService(PaymentService):
    """Placeholder for Cashfree UPI flows."""

    provider_name = "cashfree_upi"

    def create_session(self, *args, **kwargs) -> dict:
        raise NotImplementedError("Wire Cashfree Orders API + return payment_session_id.")
