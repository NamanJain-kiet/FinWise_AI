"""
FinWise_AI — OTP hashing, generation, and policy constants.

- 6-digit codes (cryptographically random)
- Werkzeug password hashing (scrypt) for storage — never store plaintext OTPs
- Timing-safe verification via check_password_hash
"""

from __future__ import annotations

import secrets

from werkzeug.security import check_password_hash, generate_password_hash

OTP_TTL_MINUTES = 5
MAX_OTP_ATTEMPTS = 3
PRE_2FA_SESSION_MINUTES = 10
LOGIN_OTP_RESEND_SECONDS = 60
UPI_OTP_RESEND_SECONDS = 60


def generate_otp_code() -> str:
    """Six-digit numeric OTP as a string (100000–999999)."""
    return str(secrets.randbelow(900_000) + 100_000)


def hash_otp(otp_plain: str) -> str:
    """Store-safe hash for a one-time code (includes salt)."""
    return generate_password_hash(otp_plain.strip(), method="scrypt")


def verify_otp_hash(otp_plain: str, otp_hash: str | None) -> bool:
    if not otp_plain or not otp_hash:
        return False
    return check_password_hash(otp_hash, otp_plain.strip())
