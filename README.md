# Pravaah 27 API

## 1. Local trial in PowerShell

This workspace already has .venv, a random secret in .env and local.db. On another machine use Python 3.12, run `uv venv --python 3.12`, then `uv pip install -r requirements.txt`. Copy .env.example to .env and fill JWT_SECRET using `uv run --no-project python -c "import secrets;print(secrets.token_hex(32))"`. Keep secrets out of source control.

```
.venv/Scripts/python.exe -m alembic upgrade head
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs. Use POST /api/auth/register with a name, email, username (3–32 letters, digits or underscores) and password (12–128 characters). Copy access_token into Authorize. Tokens expire after one hour. Use POST /api/auth/login to obtain another.

The Accommodation form loads room rates and stay windows from `GET /api/accommodation/catalog`. FastAPI calculates the quote and checks capacity on every selected day before showing the UPI QR. A slot is held for 20 minutes, and submitted receipts keep the slot while awaiting review. Use **Dashboard → Review UPI payments** to verify and approve the receipt. Approval confirms the hostel category, room type, and days.

Try POST /api/passes with {"days":[1],"pass_type":"Day Pass","reference":"DEMO123","events":{"1":["Dance"]}}. In a separate organizer account review /api/admin/payments against bank records, including amount, payer, pass and days. Approve through POST /api/admin/payments/{pid}. GET /api/passes now returns ticket.qr and the confirmed events by day. Encode only that token as QR. Scanner accounts POST /api/scan with {"qr":"...","day":1,"action":"entry"}, then action event with event set to Dance, then exit. The scanner supplies the day in this prototype.

## 2. Supabase staging

Use a new PostgreSQL project. Disable the Supabase Data API before migrating so the tables are only accessed through FastAPI. In Connect choose the session pooler URI. URL-encode the password and set DATABASE_URL in .env using the format below. Never put this in browser JS.

`postgresql+psycopg://USER:PASSWORD@HOST:5432/postgres?sslmode=require`

Run Alembic upgrade again and restart. Local data stays local. Register a trusted organizer yourself. Verify the account ID independently, since password signup does not verify email ownership. In SQL Editor grant the role with `UPDATE users SET role='admin' WHERE id='YOUR_VERIFIED_ID';`. Repeat with scanner for gate staff. Never promote by email alone.

## 3. Firebase and frontend

Enable Google sign-in in Firebase Authentication and authorize pravaah27frontend.vercel.app. Register a Firebase web app. Keep the Admin service account JSON outside the repo and set GOOGLE_APPLICATION_CREDENTIALS to its path. Restart. After Firebase signInWithPopup, send {id_token: await result.user.getIdToken(), username} to POST /api/auth/google. Username is required on first login only. Existing password accounts are never automatically linked.

Replace local profile and pass reads in profile.html with GET /api/me and GET /api/passes. Save edits with PUT /api/me. Use Authorization: Bearer followed by the API token. Keep tokens in memory. Set FRONTEND_ORIGINS to comma-separated exact origins without trailing slashes.

## 4. Render staging

Push the backend without secrets to a private repository. Create a Render Blueprint from render.yaml, enter DATABASE_URL and add firebase.json as a secret file. Set GOOGLE_APPLICATION_CREDENTIALS=/etc/secrets/firebase.json. Configure the four SMTP variables in .env.example for optional sponsor alerts over TLS on port 465. Without SMTP, inquiries still save. Test /health, /docs and the pass flow on staging.

## Razorpay Test Mode

Run `alembic upgrade head` on the configured database. In Razorpay Test Mode, generate an API key and set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` in the backend environment. Restart FastAPI. The frontend receives only the public key and the server-created order. Enable automatic payment capture in Razorpay.

Use the Register page from the same frontend origin you authorized. The pass catalog uses last year's checkout prices and event selections. Visitors can view the event schedule. Day and Fest pass buyers can select events. Verified IITBBS Google accounts qualify for one free participant, subject to the previous duplicate-pass rules.

On a publicly reachable HTTPS backend, configure the Razorpay `payment.captured` webhook at `/api/payments/webhook` and set its signing secret in `RAZORPAY_WEBHOOK_SECRET`. This completes capture if the checkout browser closes. Test Mode checkout can also confirm directly from the browser while running locally. Open Profile to see a confirmed pass per participant with its own QR and selected events.

The manual `POST /api/passes` route is available only for the isolated SQLite prototype when `ENABLE_LOCAL_PROTOTYPE_ORDERS=1` is explicitly set. It stays disabled on Render and whenever Razorpay credentials are set. Paid accommodation is a separate flow.

## Staff roles

Apply Alembic migrations before opening the staff dashboard. Provision the first Primary SuperAccount once from a server terminal with access to the configured database. Use the intended organizer's verified user ID from their authenticated `GET /api/me` response.

```powershell
.venv\Scripts\python.exe -m src.users.bootstrap_primary --user-id YOUR_VERIFIED_USER_ID
```

Open **Profile → Open staff dashboard**. Admins can see gate attendance. SuperAdmins can change roles between User and Admin. SuperAccounts can manage lower staff roles and see financial totals. The Primary can appoint another SuperAccount and transfer Primary to an existing SuperAccount. Role decisions use the current account from the database on every request. The legacy Scanner role retains scanning access.

For QR payments, open **Dashboard → Review UPI payments** as an Admin, SuperAdmin or SuperAccount (including the Primary). The account holder checks the actual settled credit in the QR recipient's bank or UPI history. A trusted database operator then adds its 12-digit `utr` and credited `amount` in rupees to Supabase **Table Editor → upi_credits**. Record only incoming credits independently seen in the recipient account. Buyers and dashboard staff cannot write credits through the website.

Refresh the review queue and compare the payer details on the proof with the recipient record before approving. FastAPI requires a matching recorded UTR and the exact order amount before issuing a pass and unlocking its selected events. The static QR has no automatic bank connection. Existing approved passes are unaffected.

### Payment history and Drive archive

**Dashboard → Payment history** lists approved UPI payments and downloads the original screenshots from Supabase. The same payment-review roles control access to the history and receipt downloads.

After approval, FastAPI attempts to copy the screenshot to the private `Payments` folder in the background. **Payment history → Copy to Payments folder** can backfill an older receipt or retry a copy. A Drive error leaves the approved pass and the original screenshot available. A successful copy adds an **Open Drive copy** link.

Enable the Google Drive API and give the archive identity permission to upload to the configured private PRAVAAH root. The default service account can upload to a Shared Drive. For a My Drive folder, use OAuth credentials for the Google account that owns or can upload to the folder:

1. In Google Cloud, configure Google Auth Platform and create a **Desktop app** OAuth client. If the OAuth app is in Testing, add the archive Google account as a test user. Download the client JSON to a private location.
2. In the Google Cloud CLI, sign in as that Google account using your downloaded client JSON.

```powershell
gcloud auth application-default login --client-id-file="C:/path/to/drive-client.json" --scopes="https://www.googleapis.com/auth/drive,https://www.googleapis.com/auth/cloud-platform"
```

3. Set `GOOGLE_DRIVE_ARCHIVE_CREDENTIALS` to the generated `application_default_credentials.json` path printed by gcloud. Keep the JSON out of Git. This setting applies only to Drive uploads. Restart FastAPI.

Run the following commands from the backend folder to check the Drive folder or retry all outstanding approved copies.

```powershell
.venv\Scripts\python.exe -m src.fest.archive_payment_proofs --folder-only
.venv\Scripts\python.exe -m src.fest.archive_payment_proofs
```

Drive permissions control access to the copy.

### Accommodation gauges

The gauges read the existing `accommodations` table. Set `category` to `boys` or `girls`, and `room_type` to `single` or `common`. A record with a room assigned counts as one assigned guest for each selected stay day. Existing records without both labels still count in the overall totals.

In Supabase, add `room_capacity` to an existing `settings.data` JSON object without removing its other keys. Use day keys `"0"`, `"1"`, `"2"`, and `"3"`, each with available guest spaces under `boys_single`, `boys_common`, `girls_single`, and `girls_common`. The dashboard displays an unconfigured capacity as unset. With **All days**, each gauge shows its busiest day by assigned guests, then by requests.

## Before public launch

Confirm prices, dates, pass entitlements, team sizes, room capacity and payment verification rules. Currently staff review free-form orders manually. Add server-side day enforcement and overnight gate reconciliation, room allocation, rate limits and request size limits, attachment malware scanning and retention rules, email recovery, role administration and audit reporting. Sponsor attachments are stored in PostgreSQL, max 8 MiB, with PDF/JPEG/PNG header checks only. Test concurrent scans and payment approvals on PostgreSQL before opening registration.
