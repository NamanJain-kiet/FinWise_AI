# FinWise_AI security features (localhost, no paid APIs)

This project implements **email OTP** (real SMTP), **simulated SMS OTP** (terminal / dev log), and **TOTP / Google Authenticator** for login and UPI linking.

## Automatic `.env` on first run

If `.env` does not exist but `.env.example` does, **starting the Flask app once** copies the example to `.env`. Edit that file with your real Gmail + App Password.

**Windows:** run `.\Setup-SPFT.ps1` from the project folder (creates `.venv`, installs deps, runs `scripts/verify_live_config.py`).

**Check SMTP without starting the app:**

```bash
python scripts/verify_live_config.py
python scripts/verify_live_config.py --send-test you@gmail.com
```

## Gmail SMTP (App Password)

1. Enable **2-Step Verification** on the Google account.
2. Open **Google Account → Security → App passwords** and create an app password for “Mail”.
3. Create or edit `.env` in the project root:

```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your.email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
```

4. Restart the Flask app. OTP emails use subject **Your OTP Verification Code**.

If SMTP is not set, OTPs are printed in the **terminal** where you run the server.

## Simulated SMS

With `SMS_PROVIDER=console` (default), SMS is **not** sent over the network. The same 6-digit code is logged as:

```text
[DEV MODE SMS OTP]: 123456 sent to ******3210 (simulated)
```

## Google Authenticator (TOTP)

1. Sign in → **Profile** → **Manage two-factor authentication** (`/security/2fa`).
2. Click **Start 2FA setup**, scan the QR in Google Authenticator, enter the 6-digit code, submit.
3. Next login: after password, complete **`/login/2fa`** with either the authenticator or **email OTP** (use **Send email code**).

Optional: check **Trust this device for 30 days** to skip 2FA on that browser (signed cookie).

## OTP policy

- **TTL:** 5 minutes  
- **Storage:** OTPs are **hashed** in the database (`werkzeug` scrypt-style hashing).  
- **Attempts:** 3 failed attempts then you must request a new code (login email resend or UPI resend).

## API / route reference

| Route | Purpose |
|--------|---------|
| `POST /send_otp` | Issue login email OTP during `/login/2fa` (JSON). |
| `POST /verify_2fa`, `POST /verify_otp` | Same as submitting the second-factor form. |
| `GET /enable_2fa` | Redirects to `/security/2fa` (logged-in). |
| `GET/POST /link_upi` | Alias of `/add_upi`. |
| `GET/POST /verify_upi_otp` | Alias of `/verify_upi`. |

## Production notes

- Run behind **HTTPS** so session cookies and trusted-device tokens are not exposed on the network.
- Replace console SMS with **Twilio** / **MSG91** only if you accept provider cost and India DLT rules.
- Rotate `SECRET_KEY` and `ENCRYPTION_KEY` via environment variables; never commit secrets.
