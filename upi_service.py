"""
UPI utilities and provider stubs for FinWise_AI.

Simulates UPI deep links and QR generation. Real providers (Razorpay, PhonePe, GPay)
can be implemented by subclassing UpiPaymentProvider.
"""

from __future__ import annotations

import io
import re
import urllib.parse
from abc import ABC, abstractmethod
from typing import Optional, Tuple

import qrcode
from qrcode.constants import ERROR_CORRECT_M

# Basic UPI VPA pattern: user@provider (labels may contain dots/hyphens)
UPI_PATTERN = re.compile(r"^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z0-9.\-_]{2,64}$")


def validate_upi_id(upi_id: str) -> Tuple[bool, Optional[str]]:
    """Return (ok, error_message)."""
    if not upi_id or not isinstance(upi_id, str):
        return False, "UPI ID is required."
    raw = upi_id.strip()
    if not UPI_PATTERN.match(raw):
        return False, "Invalid UPI ID format. Expected something like name@upi."
    return True, None


def mask_upi_id(upi_id: str) -> str:
    """
    Mask UPI for display/storage, e.g. na***@paytm / ab***@upi
    Keeps first 2 local-part chars and full domain.
    """
    if not upi_id:
        return ""
    raw = upi_id.strip()
    if "@" not in raw:
        return "***"
    local, _, domain = raw.partition("@")
    if len(local) <= 2:
        masked_local = "*" * len(local) if local else "**"
    else:
        masked_local = local[:2] + "***"
    return f"{masked_local}@{domain}"


def build_upi_deep_link(
    payee_upi: str,
    payee_name: str,
    amount: Optional[float] = None,
    currency: str = "INR",
    note: Optional[str] = None,
    txn_ref: Optional[str] = None,
) -> str:
    """Build standard UPI intent URI (Google Pay / generic UPI).

    When ``amount`` is None, ``am`` is omitted so the payer enters the amount (collect / static QR).
    """
    params = {
        "pa": payee_upi.strip(),
        "pn": (payee_name or "Payee").strip()[:50],
        "cu": currency,
    }
    if amount is not None:
        params["am"] = f"{float(amount):.2f}"
    if note:
        params["tn"] = note[:80]
    if txn_ref:
        params["tr"] = txn_ref[:35]
    query = urllib.parse.urlencode(params)
    return f"upi://pay?{query}"


def qr_png_bytes(upi_uri: str, box_size: int = 8) -> bytes:
    """Return PNG image bytes for a UPI URI QR code."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_M,
        box_size=box_size,
        border=2,
    )
    qr.add_data(upi_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class UpiPaymentProvider(ABC):
    """Hook for future Razorpay / PhonePe / Google Pay integrations."""

    name: str = "base"

    @abstractmethod
    def create_payment_intent(
        self,
        payee_upi: str,
        payee_name: str,
        amount: float,
        currency: str,
        note: Optional[str],
    ) -> dict:
        """Return provider-specific payload (order id, client secret, etc.)."""
        raise NotImplementedError


class SimulatedUpiProvider(UpiPaymentProvider):
    """No external API; returns deep link + simulated reference."""

    name = "simulated"

    def create_payment_intent(
        self,
        payee_upi: str,
        payee_name: str,
        amount: float,
        currency: str = "INR",
        note: Optional[str] = None,
    ) -> dict:
        from uuid import uuid4

        ref = f"SPFT{uuid4().hex[:12].upper()}"
        uri = build_upi_deep_link(payee_upi, payee_name, amount, currency, note, txn_ref=ref)
        return {
            "provider": self.name,
            "upi_uri": uri,
            "reference": ref,
        }


# Placeholders for future real integrations (structure only)
class RazorpayUpiProvider(UpiPaymentProvider):
    name = "razorpay"

    def create_payment_intent(
        self, payee_upi: str, payee_name: str, amount: float, currency: str, note: Optional[str]
    ) -> dict:
        raise NotImplementedError("Wire Razorpay UPI when keys are configured.")


class PhonePeUpiProvider(UpiPaymentProvider):
    name = "phonepe"

    def create_payment_intent(
        self, payee_upi: str, payee_name: str, amount: float, currency: str, note: Optional[str]
    ) -> dict:
        raise NotImplementedError("Wire PhonePe API when merchant credentials exist.")


class GooglePayIntentProvider(UpiPaymentProvider):
    name = "gpay_intent"

    def create_payment_intent(
        self, payee_upi: str, payee_name: str, amount: float, currency: str, note: Optional[str]
    ) -> dict:
        raise NotImplementedError("Use Android intent integration on mobile clients.")
