import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
except ImportError:
    pass


IS_VERCEL = os.environ.get("VERCEL") == "1" or bool(os.environ.get("VERCEL_ENV"))


class Config:
    IS_VERCEL = IS_VERCEL
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{os.path.abspath('database.db')}")
    SMS_PROVIDER = os.environ.get("SMS_PROVIDER", "console")
    # Twilio — non-secret flags exposed to app; secrets stay in os.environ only
    TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "")
    TWILIO_MESSAGING_SERVICE_SID = os.environ.get("TWILIO_MESSAGING_SERVICE_SID", "")
    TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER", "")
    TWILIO_REGION = os.environ.get("TWILIO_REGION", "")
    TWILIO_EDGE = os.environ.get("TWILIO_EDGE", "")
    TWILIO_STATUS_CALLBACK_URL = os.environ.get("TWILIO_STATUS_CALLBACK_URL", "")
    TWILIO_VALIDATE_WEBHOOK = os.environ.get("TWILIO_VALIDATE_WEBHOOK", "true").lower() in (
        "1",
        "true",
        "yes",
    )
    SQLALCHEMY_ECHO = False
    # Optional: enables Google Maps on /map and server-side reverse geocoding for transactions
    GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    JSON_SORT_KEYS = False


def _validate_vercel_environment() -> None:
    if not IS_VERCEL:
        return

    required = (
        "DATABASE_URL",
        "SECRET_KEY",
        "ENCRYPTION_KEY",
        "UPI_WEBHOOK_SECRET",
        "SPFT_ADMIN_PASSWORD",
    )
    missing = [name for name in required if not os.environ.get(name, "").strip()]
    if missing:
        raise RuntimeError(
            "Missing required Vercel environment variables: " + ", ".join(missing)
        )

    if os.environ["DATABASE_URL"].strip().lower().startswith("sqlite:"):
        raise RuntimeError(
            "Vercel requires a persistent external database; SQLite files are not durable."
        )
    if Config.SECRET_KEY == "dev-secret-change-me":
        raise RuntimeError("Set SECRET_KEY to a unique production secret on Vercel.")
    if os.environ["UPI_WEBHOOK_SECRET"] == "dev-upi-webhook-secret":
        raise RuntimeError("Set UPI_WEBHOOK_SECRET to a unique production secret on Vercel.")
    if os.environ["SPFT_ADMIN_PASSWORD"] == "admin123":
        raise RuntimeError("Set SPFT_ADMIN_PASSWORD to a unique production password on Vercel.")


_validate_vercel_environment()

