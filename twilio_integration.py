"""
Twilio Programmable SMS for FinWise_AI OTP.

Configured entirely via environment variables (.env). See .env.example.

Auth (pick one):
  - TWILIO_ACCOUNT_SID + TWILIO_AUTH_TOKEN (default)
  - TWILIO_API_KEY + TWILIO_API_SECRET + TWILIO_ACCOUNT_SID (API key auth)

Sender (pick one):
  - TWILIO_MESSAGING_SERVICE_SID — recommended for production / multiple numbers
  - TWILIO_PHONE_NUMBER — E.164, e.g. +15017122661

Optional:
  TWILIO_REGION, TWILIO_EDGE — data residency / edge (e.g. region=au1, edge=sydney)
  TWILIO_STATUS_CALLBACK_URL — delivery receipts (use public URL + /webhook/twilio/sms-status)
  TWILIO_VALIDITY_PERIOD — seconds (carrier-dependent)
  TWILIO_MAX_PRICE — USD max per message (trial / budgeting)
  TWILIO_SHORTEN_URLS — true/1 to enable link shortening in body (if you add URLs)
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple


def _truthy(val: str) -> bool:
    return val.lower().strip() in ("1", "true", "yes", "on")


def build_twilio_client():
    """Construct twilio.rest.Client from env."""
    from twilio.rest import Client

    account_sid = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
    api_key = os.environ.get("TWILIO_API_KEY", "").strip()
    api_secret = os.environ.get("TWILIO_API_SECRET", "").strip()
    region = os.environ.get("TWILIO_REGION", "").strip() or None
    edge = os.environ.get("TWILIO_EDGE", "").strip() or None

    client_kw: Dict[str, Any] = {}
    if region:
        client_kw["region"] = region
    if edge:
        client_kw["edge"] = edge

    if api_key and api_secret and account_sid:
        return Client(api_key, api_secret, account_sid, **client_kw)
    if account_sid and auth_token:
        return Client(account_sid, auth_token, **client_kw)
    return None


def send_twilio_sms(to_e164: str, body: str) -> Tuple[bool, str, Optional[str]]:
    """
    Send one SMS. Returns (success, error_message, message_sid).
    """
    client = build_twilio_client()
    if not client:
        return (
            False,
            "Twilio: set TWILIO_ACCOUNT_SID + TWILIO_AUTH_TOKEN "
            "(or TWILIO_API_KEY + TWILIO_API_SECRET + TWILIO_ACCOUNT_SID).",
            None,
        )

    ms_sid = os.environ.get("TWILIO_MESSAGING_SERVICE_SID", "").strip()
    from_num = os.environ.get("TWILIO_PHONE_NUMBER", "").strip()
    if not ms_sid and not from_num:
        return False, "Twilio: set TWILIO_MESSAGING_SERVICE_SID or TWILIO_PHONE_NUMBER.", None

    create_kw: Dict[str, Any] = {"to": to_e164, "body": body}
    if ms_sid:
        create_kw["messaging_service_sid"] = ms_sid
    else:
        create_kw["from_"] = from_num

    status_cb = os.environ.get("TWILIO_STATUS_CALLBACK_URL", "").strip()
    if status_cb:
        create_kw["status_callback"] = status_cb

    vp = os.environ.get("TWILIO_VALIDITY_PERIOD", "").strip()
    if vp.isdigit():
        create_kw["validity_period"] = int(vp)

    mp = os.environ.get("TWILIO_MAX_PRICE", "").strip()
    if mp:
        try:
            create_kw["max_price"] = float(mp)
        except ValueError:
            pass

    if _truthy(os.environ.get("TWILIO_SHORTEN_URLS", "")):
        create_kw["shorten_urls"] = True

    try:
        from twilio.base.exceptions import TwilioRestException

        msg = client.messages.create(**create_kw)
        return True, "", getattr(msg, "sid", None)
    except TwilioRestException as e:
        return False, f"Twilio {getattr(e, 'code', '')}: {getattr(e, 'msg', str(e))}".strip(), None
    except Exception as e:
        return False, str(e)[:500], None


def validate_twilio_webhook_signature(
    full_url: str,
    post_params: Dict[str, str],
    twilio_signature: Optional[str],
    auth_token: Optional[str] = None,
) -> bool:
    """Validate X-Twilio-Signature for incoming status callbacks."""
    token = (auth_token or os.environ.get("TWILIO_AUTH_TOKEN", "")).strip()
    if not token or not twilio_signature:
        return False
    try:
        from twilio.request_validator import RequestValidator

        return bool(RequestValidator(token).validate(full_url, post_params, twilio_signature))
    except Exception:
        return False
