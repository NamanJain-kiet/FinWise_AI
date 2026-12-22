# FinWise_AI

FinWise_AI is a full-stack **personal and household finance** web application with **role-based access** (`Parent`, `Child`, `Individual`, `Admin`). It is built with **Flask**, **SQLAlchemy**, **Bootstrap 5**, **Chart.js**, and **Socket.IO**, and targets **Indian banking and UPI-style** usage patterns in the product UI.

This document doubles as a **synopsis / report outline**: problem, solution, modules, stack, security, setup, and route index.

---

## 1. Executive summary

| Item | Description |
|------|-------------|
| **Purpose** | Single workspace for budgets, transactions, multi-bank context, UPI-style pay/receive flows, family approvals, exports, maps, and administration. |
| **Users** | Parents, minors (child profiles), adults on **Individual (18+)** accounts, and system **Admin**. |
| **Differentiators** | Linked **Parent + Individual** profiles on one email with in-app switching; **Report download** (IST calendar month, full IST year, or custom inclusive book dates) to a **self-contained HTML sheet** with sort/filter, themes, frozen columns, and **copy-visible-as-TSV**; optional **email OTP (2FA)**; real-time **notifications**; **transaction map** for geo-tagged entries. |
| **Stack** | Flask, SQLAlchemy, SQLite (default), Socket.IO, Bootstrap 5, Chart.js. |

---

## 2. Problem statement

Household finance tools often split **parental oversight**, **minor-appropriate UX**, and **adult-only personal finance** across separate products. Teams also need a **coherent ledger**: budgets, goals, charts, exports, and payment-style flows that **stay consistent** with bank-linked context and in-app reporting—without mixing production payment settlement into the application layer.

---

## 3. Proposed solution (FinWise_AI)

- **Unified ledger** for income and expenses with categories, filters, and dashboard charts (including weekday intensity visualization).
- **Multi-bank accounts**: Indian bank catalog, IFSC, balances, masked identifiers in lists, optional UPI-linked mobile per account, **primary account** selection, in-app **@spft** style addresses for pay/receive context.
- **UPI-style experience**: link/verify VPA and mobile, PIN- and OTP-style steps, pay and receive paths, **UPI history** alongside manual transactions. **Final settlement** is always confirmed in the user’s **official banking channels**; FinWise_AI models in-app status and balances for the workspace.
- **Report download**: `GET /reports/transactions` to choose **IST month**, **full IST calendar year**, or **custom inclusive dates**; export **`GET /export/transactions/spft-sheet.html`** (query-driven; defaults to current IST month when parameters are omitted). End-user **plain CSV** export was removed in favour of this HTML workflow; **admin** transaction export in **CSV** remains where implemented for staff use.
- **Family governance**: child accounts, **Approvals** queue, parent **child view** with **return to parent**, optional **location** context for child flows where enabled.
- **Individual (18+)** mode: dedicated dashboard sections and hubs (transactions, budget, charts/reports, report download) without parent-only UI.
- **Engagement**: saving goals with reminders (navbar indicator), smart budget cards (e.g. 60% / 80% / 95% of monthly cap), notifications, optional **AI assistant** and voice entry from the **+** menu, **About**, **Support**, **Feedback**, and **Download** public pages.
- **Administration**: dashboards, users, transactions, analytics, feedback handling, activity feed with maintenance actions.

---

## 4. Feature catalogue (by module)

### 4.1 Authentication & profile
- Register (Parent / Child / Individual), login, logout.
- **Profile**: name, nickname, theme, monthly budget, account maintenance.
- **Security & 2FA**: optional email OTP on sign-in; PyOTP-backed flows where configured.
- **Linked accounts**: same email may hold **Parent** and **Individual** profiles; navbar **switch** and **Back to Parent** when viewing a child account.

### 4.2 Core finance
- Create/delete transactions; categories; income vs expense.
- **Dashboard**: aggregates, Chart.js (trend, UPI vs manual, weekday heatmap, week-over-week where applicable), smart insight cards when a monthly budget exists.
- **Budget**: monthly cap with quick update; threshold messaging on the dashboard.
- **Saving goals**: list, create, update, delete, progress, optional deadline reminders.

### 4.3 Banks & UPI
- **Bank accounts** list, add, sync, set primary, remove (with safeguards).
- **Link UPI**, verify VPA / mobile (including OTP-style steps where used).
- **Pay via UPI**, PIN entry, transaction status views.
- **UPI transactions** history.
- **Currency** conversion API hook for multi-currency display where enabled.

### 4.4 Reporting & geography
- **Report options** page: month / year / custom range; drives HTML export filename and query scope.
- **HTML transaction sheet**: printable-friendly layout, watermarks as implemented, row detail, **Copy visible as TSV** for spreadsheet paste.
- **Map**: transactions with stored latitude/longitude (parent view can aggregate child data where designed).

### 4.5 Family & approvals
- Children list, add, remove; **view as child**; exit child view.
- **Approvals**: list, approve, deny child (and related) requests; UPI pending-approval paths where applicable.
- **Child activity** views for parents where routed.
- **Location ping** APIs for optional child-location checks.

### 4.6 Notifications & realtime
- Socket.IO backed **notification** dropdown and badge; activity feed updates for admin.

### 4.7 Admin panel
- Separate admin session model (admin login).
- Users, transactions, analytics, feedback (view/reply workflow), **activity feed** (refresh, counters, bulk delete patterns as implemented).
- **Admin CSV** export for transactions where exposed (staff-oriented).

### 4.8 UI / UX
- Responsive layout: sidebar, **bottom navigation** on small screens, **floating +** actions (add expense, UPI pay, report download, AI entry).
- **Themes**: light / dark; **UI variants** (e.g. FinTech, pastel, high contrast) where exposed (auth pages may lock variant for consistency).
- Public pages: **About**, **Support**, **Download**, professional **footer** with structured sections.
- **Auth marketing panel**: ticker, feature grid, carousel, interactive tabs (no change to form POST logic).

---

## 5. Role-wise capabilities (synopsis bullets)

| Role | Capabilities |
|------|----------------|
| **Parent** | Children, approvals, child view, multi-bank and UPI context, reports, map (with child data where applicable), notifications. |
| **Child** | Reduced dashboard, approvals queue (“my requests”), category and safety constraints, location behaviour where enabled. |
| **Individual (18+)** | Full personal ledger, individual dashboard routes, budgets, goals, charts/reports hub, report download, map, profile. |
| **Admin** | Global users/transactions/analytics/feedback/activity; operational exports as provided. |

---

## 6. Technology stack

| Layer | Technology |
|-------|------------|
| **Runtime** | Python 3.8+ |
| **Web** | Flask, Jinja2 templates |
| **ORM / DB** | SQLAlchemy; SQLite default (PostgreSQL-compatible for deployment) |
| **Realtime** | Flask-SocketIO |
| **Frontend** | Bootstrap 5, custom CSS (e.g. `static/style.css`, `static/css/auth-showcase.css`, `public-pages.css`, `footer-spft.css`) |
| **Charts** | Chart.js |
| **Security** | Werkzeug password hashing, cryptography for sensitive fields, session management, optional SMTP + OTP |

---

## 7. Security & compliance-oriented notes

- Passwords stored using **Werkzeug** hashing.
- Sensitive bank/UPI fields encrypted at rest where implemented.
- **Session-based** authentication; route guards by role and account type.
- **Audit logging** for sensitive operations (as implemented in `app.py`).
- **2FA** optional via email OTP when configured.
- UPI-style flows are **in-app**; users should **verify balances and settlement** in their bank’s official application.

---

## 8. Installation & run

### Prerequisites
- Python 3.8+
- `pip`
- Virtual environment (recommended)
- Optional: Google Maps API key, SMTP credentials for mail/OTP

### Commands

```bash
cd SPFT
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Application URL: `http://localhost:5000` (default Flask dev server).

---

## 9. Environment variables (optional)

```bash
SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key
GOOGLE_MAPS_API_KEY=your-google-maps-key
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email
SMTP_PASSWORD=your-app-password
SPFT_ADMIN_EMAIL=admin@example.com
SPFT_ADMIN_PASSWORD=change-me
```

If omitted, development defaults apply where coded.

## 10. Deploy to Vercel

Vercel's function filesystem is not a persistent database. Create a managed PostgreSQL database (for example through the Vercel Marketplace) and set these project environment variables for Production, and Preview if needed:

- `DATABASE_URL` — PostgreSQL connection string from the database provider. `postgres://` and `postgresql://` URLs are supported.
- `SECRET_KEY` — unique Flask session-signing secret.
- `ENCRYPTION_KEY` — stable Fernet key; keep the same value so encrypted bank and UPI data remains readable.
- `UPI_WEBHOOK_SECRET` — unique secret for the UPI webhook.
- `SPFT_ADMIN_PASSWORD` — unique password for the default admin account.

Generate secrets locally with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Use the first command for `SECRET_KEY` and `UPI_WEBHOOK_SECRET`; use the second for `ENCRYPTION_KEY`. Save the generated values directly in Vercel Environment Variables, not in the repository. The app now rejects missing production secrets or a SQLite `DATABASE_URL` at startup rather than silently using insecure or non-persistent defaults.

Do not expect the local `database.db` to persist on Vercel. Migrate any existing SQLite records into PostgreSQL before switching the deployment; the app does not copy those records automatically. Startup creates missing tables, but the bundled additive migrations only run for SQLite, so apply schema changes to an existing PostgreSQL database before deploying. Profile-picture files use Vercel's writable `/tmp` area and are temporary; use durable object storage if they must survive function restarts.

For email OTP delivery, also set `SMTP_USER` and `SMTP_PASSWORD` (and optionally `SMTP_SERVER` / `SMTP_PORT`). Set the Twilio or MSG91 variables when using a live SMS provider. Vercel does not create `.env` files; configure values in the Vercel project instead.

To redeploy: push the updated branch, add the variables under **Project Settings → Environment Variables**, attach/provision the PostgreSQL database, and redeploy the latest commit from **Deployments**. Check the function logs for the startup configuration errors if a required variable is missing.

---

## 11. Route index (functional map)

Paths below reflect common **URL patterns**; some aliases may exist for backwards compatibility (e.g. `/add_bank` vs `/bank-accounts/add`).

### Public & auth
- `/` — landing
- `/login`, `/register`, `/logout`
- `/login/2fa`, `/security/2fa`, `/send_otp`, `/verify_otp`, `/verify_2fa`, `/enable_2fa`
- `/about`, `/support`, `/download`, `/feedback`

### App shell (signed-in user)
- `/dashboard`, `/individual/dashboard` (+ section query variants)
- `/individual/transactions`, `/individual/budget`, `/individual/reports`
- `/transactions/create`, `/transactions/<id>/delete`
- `/categories/create`
- `/budget/update`
- `/goals`, `/set_goal`, `/update_goal/<id>`, `/delete_goal/<id>`, `/check_goal_status`
- `/bank-accounts`, `/bank-accounts/add`, `/add_bank` (alias), sync / set-primary / remove
- `/map`
- `/reports/transactions` — report option picker
- `/export/transactions/spft-sheet.html` — HTML export
- `/profile`, `/profile/switch-account/<id>`, `/profile/delete-account`
- `/children`, `/children/add`, `/children/<id>/view`, `/children/<id>/remove`, `/children/<id>/activity`, `/children/view/exit`
- `/approvals`, `/view_requests`, `/request_approval`, approve/deny endpoints, UPI pending approval routes
- UPI: `/add_upi`, `/link_upi`, `/verify_upi`, `/verify_upi_mobile`, `/upi_payment`, `/send_money`, `/process_payment`, `/enter_pin`, `/upi_transactions`, `/upi_receive`, related `/api/upi/*`, `/api/child/location_ping`, etc.

### Admin
- `/admin/login`, `/admin/logout`, `/admin/dashboard`, `/admin/users`, `/admin/transactions`, `/admin/feedback`, `/admin/analytics`, `/admin/activity`, activity-feed and delete endpoints as implemented.
- **Staff CSV:** `GET /admin/transactions?export=csv` — downloads `spft_admin_transactions.csv` (filterable by query params on the same page).

---

## 11. Suggested report / synopsis chapter map

Use as a **table of contents** for documentation or viva material:

1. **Introduction** — purpose, scope, stakeholders (Parent / Child / Individual / Admin).  
2. **Literature / product context** — household finance, UPI ecosystem context, privacy.  
3. **Requirements** — functional (ledger, banks, UPI-style, reports, family, admin) and non-functional (security, responsiveness, accessibility basics).  
4. **System architecture** — Flask app structure, templates, static assets, Socket.IO, database.  
5. **Module design** — auth, finance engine, UPI module, reporting, maps, family, notifications, admin.  
6. **Database design** — entities (User, Transaction, BankAccount, Goal, Approval, etc.—derive from models).  
7. **Security** — hashing, encryption, sessions, 2FA, audit.  
8. **UI/UX** — themes, variants, responsive shell, public pages.  
9. **Testing** — manual test matrix, any automated tests present in repo.  
10. **Deployment notes** — env vars, WSGI, HTTPS, secrets.  
11. **Conclusion & future work** — see §12.

---

## 12. Future scope (examples)

- Native mobile clients  
- Recurring transactions and bill reminders
- Additional export formats (e.g. PDF, XLSX) alongside HTML  
- Cash-flow forecasting  
- Deeper bank aggregation or regulated payment initiation (where legally permitted)  
- Stronger anomaly detection and spend recommendations  

---

## 13. License

MIT License.

---

**Project name:** FinWise_AI  
**Repository role:** Academic / portfolio / internal prototype friendly; configure secrets and policies before any public deployment.
# FinWise_AI
