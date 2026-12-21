# FinWise_AI — Run instructions (with UPI features)

## 1. Environment

- Python 3.10+ recommended.
- Create/activate a virtual environment in the project root.

```bash
cd "c:\Users\jain4\OneDrive\Desktop\Major Project - VI Sem\SPFT"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Configuration (optional)

- `SECRET_KEY` — Flask session secret (default in `config.py` is dev-only).
- `DATABASE_URL` — Defaults to SQLite file `database.db` in the project folder.
- `UPI_WEBHOOK_SECRET` — Shared secret for `POST /webhook/upi/confirm` (default: `dev-upi-webhook-secret`).
- `ENCRYPTION_KEY` — Fernet key for bank/UPI encryption (if unset, a new key is generated each run; existing encrypted fields become unreadable across restarts).
- `SMTP_USER` / `SMTP_PASSWORD` (and optionally `SMTP_SERVER`, `SMTP_PORT`) — **Required for real email OTP** when linking a **VPA**; without SMTP the code is logged to the server console in dev.
- **SMS OTP (mobile / “UPI number”)** — Set `SMS_PROVIDER` to `twilio` or `msg91` for real delivery:
  - **Twilio** (official SDK, `twilio_integration.py`): `SMS_PROVIDER=twilio`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`. Sender: **`TWILIO_MESSAGING_SERVICE_SID`** (recommended) **or** `TWILIO_PHONE_NUMBER`. Optional: `TWILIO_REGION`, `TWILIO_EDGE`, `TWILIO_STATUS_CALLBACK_URL` (public URL ending in `/webhook/twilio/sms-status`), `TWILIO_VALIDITY_PERIOD`, `TWILIO_MAX_PRICE`, `TWILIO_SHORTEN_URLS`, API key auth (`TWILIO_API_KEY` + `TWILIO_API_SECRET`). Local callbacks: use ngrok and set `TWILIO_VALIDATE_WEBHOOK=false` only while testing without valid signatures.
  - **MSG91 (India):** `MSG91_AUTHKEY`, `MSG91_TEMPLATE_ID` — DLT-approved template with OTP in `##var1##` (Flow API body sends `var1` = code).
  - **Dev:** `SMS_PROVIDER=console` — OTP is printed in the terminal only.
  - NPCI/bank OTP and UIDAI Aadhaar / PAN verification are **not** available as open APIs; this app verifies **possession of the phone** via your SMS provider only.

## 3. Database

On first start, tables are created automatically. For existing SQLite databases, additive columns are applied via `db_migrations.py` (no manual migration step for demos).

## 4. Run the app

```bash
python app.py
```

Open `http://127.0.0.1:5000`. Register a parent, then optionally add a child from **Children**.

## 5. Try UPI flows

1. **Link UPI** — Sidebar **Link UPI** → tab **UPI ID (VPA)** + email OTP, or tab **Mobile** + **real SMS OTP** (Twilio/MSG91) → verify on the live page (auto-submit when 6 digits entered).
2. **Pay via UPI** — **Send payment OTP** → fill payee, amount, OTP → submit → QR and deep link appear; after ~2.5s a background thread marks the txn **success** (check **Dashboard** / **UPI history**).
3. **Child over ₹2000** — Log in as child, start a UPI payment above ₹2000 → entry goes to **Approvals** for the parent → parent approves → txn completes as UPI success.
4. **Webhook** — Example:

```bash
curl -X POST http://127.0.0.1:5000/webhook/upi/confirm ^
  -H "Content-Type: application/json" ^
  -d "{\"secret\":\"dev-upi-webhook-secret\",\"transaction_id\":1,\"status\":\"success\"}"
```

(Use your real `transaction_id` from the DB or UI.)

5. **Export** — **Monthly report** (HTML sheet) includes payment method, payee, UPI status, and timestamp; use **Copy visible (TSV)** in the sheet for spreadsheets.

## 6. Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```

## 7. Architecture notes

- **Threading** — Simulated delayed UPI confirmation (`schedule_upi_confirmation`). Swap for **Celery** + a real queue when you integrate Razorpay/PhonePe.
- **Providers** — See `upi_service.py` (`SimulatedUpiProvider`, stubs for Razorpay/PhonePe/Google Pay).
