import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
except ImportError:
    pass


class Config:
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


