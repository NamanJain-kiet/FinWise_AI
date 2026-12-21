"""
SMS OTP delivery for UPI mobile linking.

Supports:
  - twilio   — https://www.twilio.com/ (works in India with approved sender)
  - msg91    — https://msg91.com/ (DLT-registered template required in India)
  - console  — logs only (development)

NPCI/bank-verified OTP and UIDAI/PAN KYC are not available to arbitrary web apps;
this module proves possession of the phone number via your SMS gateway (real integration).
"""

from __future__ import annotations

import os
import re
from typing import Optional, Tuple

import requests

# DLT / template registration is mandatory for commercial SMS in India; configure your provider accordingly.

_SMS_FALLBACK_LOGGED = False


def get_sms_provider() -> str:
    """
    Active provider: console | twilio | msg91.
    If SMS_PROVIDER requests Twilio/MSG91 but API keys are missing, falls back to console (dev-friendly).
    """
    global _SMS_FALLBACK_LOGGED
    raw = (os.environ.get("SMS_PROVIDER") or "console").lower().strip()
    if raw in ("", "console", "dev", "local"):
        return "console"
    if raw == "twilio":
        sid = (os.environ.get("TWILIO_ACCOUNT_SID") or "").strip()
        token = (os.environ.get("TWILIO_AUTH_TOKEN") or "").strip()
        if not sid or not token:
            if not _SMS_FALLBACK_LOGGED:
                print(
                    "[SMS] SMS_PROVIDER=twilio but Twilio keys are empty — using console mode (OTP in terminal)."
                )
                _SMS_FALLBACK_LOGGED = True
            return "console"
        return "twilio"
    if raw == "msg91":
        if not (os.environ.get("MSG91_AUTHKEY") or "").strip() or not (
            os.environ.get("MSG91_TEMPLATE_ID") or ""
        ).strip():
            if not _SMS_FALLBACK_LOGGED:
                print("[SMS] SMS_PROVIDER=msg91 but MSG91 keys missing — using console mode.")
                _SMS_FALLBACK_LOGGED = True
            return "console"
        return "msg91"
    return "console"


def is_console_sms_mode() -> bool:
    """True when no real SMS carrier is selected (OTP only in server logs / UI hint)."""
    return get_sms_provider() == "console"


def validate_indian_mobile(raw: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Accept 10-digit Indian mobile or +91 prefix.
    Returns (ok, e164_like_for_sms, error_message). e164 format: +919876543210
    """
    if not raw or not isinstance(raw, str):
        return False, None, "Mobile number is required."
    digits = re.sub(r"\D", "", raw.strip())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) != 10:
        return False, None, "Enter a valid 10-digit Indian mobile registered on UPI."
    if digits[0] not in "6789":
        return False, None, "Invalid mobile prefix for Indian numbers."
    return True, f"+91{digits}", None


def mask_mobile(e164: str) -> str:
    """Display e.g. ******3210"""
    d = re.sub(r"\D", "", e164 or "")
    if len(d) < 4:
        return "****"
    return "******" + d[-4:]


def _twilio_send(to_e164: str, body: str) -> Tuple[bool, str]:
    """Send via official Twilio Python SDK (twilio_integration)."""
    try:
        from twilio_integration import send_twilio_sms

        ok, err, sid = send_twilio_sms(to_e164, body)
        if ok and sid:
            print(f"[Twilio] MessageSid={sid}")
        return ok, err
    except ImportError:
        return False, "Install the Twilio SDK: pip install twilio"


def _msg91_flow_send(to_e164: str, otp: str) -> Tuple[bool, str]:
    """MSG91 Flow API — template must include ##var1## (or your mapped variable) for OTP."""
    authkey = os.environ.get("MSG91_AUTHKEY", "").strip()
    template_id = os.environ.get("MSG91_TEMPLATE_ID", "").strip()
    if not authkey or not template_id:
        return False, "Set MSG91_AUTHKEY and MSG91_TEMPLATE_ID (DLT-approved template)."

    d = re.sub(r"\D", "", to_e164)
    if d.startswith("91") and len(d) == 12:
        mobile = d
    elif len(d) == 10:
        mobile = "91" + d
    else:
        return False, "Invalid mobile for MSG91."

    url = "https://control.msg91.com/api/v5/flow/"
    payload = {
        "template_id": template_id,
        "short_url": "0",
        "recipients": [{"mobiles": mobile, "var1": otp}],
    }
    try:
        r = requests.post(url, json=payload, headers={"authkey": authkey}, timeout=15)
        data = r.json() if r.text else {}
        if not isinstance(data, dict):
            data = {}

        t = str(data.get("type", "")).lower()
        if t in ("error", "failed"):
            return False, str(data.get("message", data.get("errors", r.text[:300])))

        if t == "success":
            return True, ""

        # Some OK responses use request_id without explicit type
        if r.status_code == 200 and data.get("request_id"):
            return True, ""

        if r.status_code >= 200 and r.status_code < 300:
            msg = str(data.get("message", "")).lower()
            if "error" in msg or "fail" in msg or "invalid" in msg:
                return False, str(data.get("message", r.text[:300]))

        return False, str(data.get("message", r.text[:300]) or "MSG91 rejected the request; check template & DLT.")
    except requests.RequestException as e:
        return False, str(e)


def send_upi_link_sms(to_e164: str, otp: str, app_short_name: str = "FinWise_AI") -> Tuple[bool, str]:
    """
    Send OTP SMS. Returns (success, error_message).
    SMS_PROVIDER: twilio | msg91 | console
    """
    provider = get_sms_provider()
    body = (
        f"{otp} is your {app_short_name} code to link your mobile for UPI tracking. "
        f"Valid 10 min. Do not share with anyone."
    )

    if provider == "console":
        print(f"[SMS:{provider}] -> {to_e164}\n{body}")
        return True, ""

    if provider == "twilio":
        return _twilio_send(to_e164, body)

    if provider == "msg91":
        ok, err = _msg91_flow_send(to_e164, otp)
        if ok:
            return True, ""
        return False, err or "MSG91 send failed."

    return False, f"Unknown SMS_PROVIDER={provider!r}. Use twilio, msg91, or console."
