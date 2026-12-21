"""
Verify SMTP so email OTP is live. Run from project root:

  python scripts/verify_live_config.py
  python scripts/verify_live_config.py --send-test your@gmail.com

Loads .env via python-dotenv (same as the Flask app).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.chdir(ROOT)


def _load_dotenv_manual(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        if key:
            os.environ[key] = val


def main() -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env", override=True)
    except ImportError:
        _load_dotenv_manual(ROOT / ".env")

    host = (os.environ.get("SMTP_SERVER") or "smtp.gmail.com").strip()
    port = int((os.environ.get("SMTP_PORT") or "587").strip() or "587")
    user = (os.environ.get("SMTP_USER") or "").strip()
    password = (os.environ.get("SMTP_PASSWORD") or "").replace(" ", "").strip()

    print("FinWise_AI live config check")
    print(f"  .env path: {ROOT / '.env'}  exists={ (ROOT / '.env').exists() }")
    print(f"  SMTP_SERVER={host}  SMTP_PORT={port}")
    print(f"  SMTP_USER={'set' if user else 'MISSING'}")
    print(f"  SMTP_PASSWORD={'set' if password else 'MISSING'}")

    if not user or not password:
        print("\n>> Not live yet: add SMTP_USER and SMTP_PASSWORD to .env (Gmail App Password).")
        print("  Restart the app after saving.")
        return 2

    ap = argparse.ArgumentParser()
    ap.add_argument("--send-test", metavar="EMAIL", help="Send a test message to this address")
    args = ap.parse_args()

    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    try:
        with smtplib.SMTP(host, port, timeout=30) as s:
            s.starttls()
            s.login(user, password)
            if args.send_test:
                msg = MIMEMultipart()
                msg["From"] = user
                msg["To"] = args.send_test.strip()
                msg["Subject"] = "FinWise_AI SMTP test"
                msg.attach(
                    MIMEText(
                        "If you see this, live email OTP will work for FinWise_AI.\n",
                        "plain",
                        "utf-8",
                    )
                )
                s.send_message(msg)
                print(f"\nOK: SMTP OK — test email sent to {msg['To']}")
            else:
                print("\nOK: SMTP username/password accepted (no email sent).")
                print("   Run: python scripts/verify_live_config.py --send-test your@gmail.com")
        return 0
    except Exception as e:
        print(f"\nFAIL: {e}")
        print("  Use a Gmail App Password (not your normal password).")
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
