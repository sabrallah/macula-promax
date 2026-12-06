# Macula — Optical Practice Management & Precision Rx Ledger

> A bespoke optical clinic and optometry practice management suite built with **Python**, **Flask**, **SQLAlchemy**, **Babel**, and **MDN-compliant modern CSS/Web APIs** — featuring interactive dual-eye astigmatism protractor dials, lens coating simulation, Moroccan Dirham (`DH` / `MAD`) billing, and strict multi-practitioner isolation.

---

## Table of Contents

1. [Overview & Key Features](#overview--key-features)
2. [Default & Admin Credentials](#default--admin-credentials)
3. [Architecture & Project Structure](#architecture--project-structure)
4. [Quick Start (Local Setup)](#quick-start-local-setup)
5. [Configuration & Environment Variables](#configuration--environment-variables)
6. [Testing & Verification](#testing--verification)
7. [Technology Stack](#technology-stack)

---

## Overview & Key Features

### Clinical Optometry & Refraction Studio
- **Interactive Dual-Eye Protractor (`OD` / `OS`)**: Live `0°–180°` SVG TABO axis protractors on the measurement form (`app/templates/measurements/form.html`). Click or drag directly on either dial to adjust `right_eye_axis` and `left_eye_axis` in real time.
- **Live Lens Coating Preview**: Selecting treatments (`White`, `Anti Blue Light`, `Anti-Reflexion`, `Mirrored`, `Transitions`, `Uni-Color`, `Degraded`, `Polarized`) dynamically previews lens sheen and updates the active coating counter.
- **Complete Optical Telemetry**: Records `SPH`, `CYL`, `AXIS` (`0°–180°`), `ADD`, `EP`, `HP`, `Prism`, and `Prism Axis` (`0°–360°`) alongside clinical notes.

### Client Dossiers & Moroccan Dirham (`DH`) Billing
- **Instant Client Directory**: Client-side live search (keyboard shortcut `/`) and demographic/insurance filters (`All`, `Male`, `Female`, `Kid`, `Social Security`).
- **Patient Dossier & Printable Rx**: Cumulative billing progress meter, visit timeline, prescription inspection modal with mini axis protractors, and a **Print Rx** sheet styled via `@media print`.
- **Moroccan Dirham Currency Formatting**: Powered by `Babel` (`babel.numbers.format_currency`) configured for `MAD` / `DH` (`#,##0.00 'DH'`), with server-side calculation and validation (`advance_amount <= total_amount`, `remaining = total - advance`).

### Security & Engineering Safeguards
- **Per-Practitioner Isolation (IDOR Protection)**: Every client and measurement endpoint enforces ownership (`client.user_id == current_user.id`).
- **Safe Authentication & Redirects**: Password hashing via `Werkzeug`, CSRF protection via `Flask-WTF`, `HttpOnly` / `SameSite=Lax` session cookies, and strict same-origin validation (`urllib.parse.urlsplit`) on post-login `next` redirects.
- **Adaptive Haute Optique UI**: Switch seamlessly between **Daylight Atelier** and **Darkroom Exam Mode** (`oklch()`, `color-mix()`, `light-dark()`, `@view-transition`, `@property`, `:has()`, `@container`, `@starting-style`).

---

## Default & Admin Credentials

### Workspace Local Database (`app.db`)
If you run the pre-initialized local SQLite database in this workspace, sign in at `http://127.0.0.1:5000/login` with:

| Field | Value |
| :--- | :--- |
| **Username** | `admin` |
| **Password** | `admin123*$` |

> [!WARNING]
> These credentials are strictly for **local development/demo**. Before deploying anywhere outside localhost, rotate the password, set `SECRET_KEY` and `ADMIN_PASSWORD` in `.env`, or delete `app.db` and re-initialize.

### Fresh Database Initialization (`init_db.py`)
When initializing a new database, `init_db.py` never hardcodes a secret in source code. You can either pass your own password via environment variables or let `init_db.py` generate a random secure password via `secrets.token_urlsafe(16)` and print it once in the terminal:

```powershell
# Option A: Specify credentials explicitly
$env:ADMIN_USERNAME = "admin"
$env:ADMIN_EMAIL = "admin@macula.local"
$env:ADMIN_PASSWORD = "ChooseAStrongPassword!"
python init_db.py

# Option B: Auto-generate a one-time secure password
python init_db.py
```

You can also create standard practitioner accounts from the registration page (`/register`).

---

## Architecture & Project Structure

```mermaid
flowchart LR
    U[Browser UI<br/>Daylight / Darkroom] --> R[Flask Blueprints<br/>auth · main · clients]
    R --> F[WTForms Validation<br/>LoginForm · ClientForm · MeasurementForm]
    F --> M[SQLAlchemy 2.x Models<br/>User · Client · Measurement]
    M --> DB[(SQLite app.db<br/>or MySQL DATABASE_URL)]
    R --> B[Babel Currency Filter<br/>MAD / DH]
    B --> T[Jinja2 Templates +<br/>Interactive Protractor JS/CSS]
```

```text
macula/
├── app/
│   ├── __init__.py            # App factory, SQLAlchemy/Login init, Babel currency filter, error handlers
│   ├── forms.py               # WTForms schemas, SelectChoice enums, axis/amount boundary validators
│   ├── models.py              # User, Client, Measurement models & SQLAlchemy 2.0 user loader
│   ├── routes/
│   │   ├── auth.py            # /login, /logout, /register + safe redirect verification
│   │   ├── main.py            # / dashboard telemetry & pending DH balances (eager joinedload)
│   │   └── clients.py         # /clients CRUD, measurements & strict ownership checks
│   ├── static/
│   │   ├── css/style.css      # OKLCH palette, light-dark(), @view-transition, @container, :has(), print Rx
│   │   └── js/main.js         # Theme transition, live client search, interactive SVG protractor dials
│   └── templates/
│       ├── base.html          # Atelier shell, SVG reticle brand, theme bootstrapper, flash stack
│       ├── index.html         # Practice dashboard & pending payments ledger
│       ├── auth/              # Split-canvas login.html & register.html
│       ├── clients/           # list.html, form.html, view.html (dossier + Rx modal)
│       ├── measurements/      # form.html (dual-eye phoropter studio + coating tiles)
│       └── errors/            # 404.html & 500.html
├── tests/
│   └── test_app.py            # End-to-end unittest suite (auth, IDOR, validation, DH currency)
├── config.py                  # Config class (SECRET_KEY, DB URI, MAD/DH currency settings)
├── init_db.py                 # Database & initial admin bootstrap script
├── run.py                     # Development WSGI entry point & shell context
├── .flaskenv                  # Default FLASK_APP / FLASK_ENV
└── requirements.txt           # Pinned Python dependencies
```

---

## Quick Start (Local Setup)

### 1. Create and Activate Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Initialize the Database
```powershell
python init_db.py
```

### 4. Run the Application
```powershell
python run.py
```

Open **`http://127.0.0.1:5000`** in your browser and sign in with the credentials listed in [Default & Admin Credentials](#default--admin-credentials).

---

## Configuration & Environment Variables

Create a `.env` file in the project root (already ignored by `.gitignore`) to customize behavior:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SECRET_KEY` | Ephemeral `secrets.token_hex(32)` in dev | Required in production (`FLASK_ENV=production`) for persistent signed sessions |
| `DATABASE_URL` | `sqlite:///app.db` | SQLAlchemy connection URI (e.g. `mysql+pymysql://user:pass@host/macula`) |
| `CURRENCY_CODE` | `MAD` | ISO-4217 currency code passed to Babel |
| `CURRENCY_SYMBOL` | `DH` | Display suffix rendered on forms, tables, and totals |
| `CURRENCY_LOCALE` | `en_US` | Number formatting locale (`en_US` → `1,250.00 DH`, `fr_MA` → `1 250,00 DH`) |
| `FLASK_DEBUG` | `1` | Set to `0` outside local development |
| `ADMIN_USERNAME` | `admin` | Initial admin username used by `init_db.py` |
| `ADMIN_EMAIL` | `admin@macula.local` | Initial admin email used by `init_db.py` |
| `ADMIN_PASSWORD` | Auto-generated if omitted | Initial admin password used by `init_db.py` |

---

## Testing & Verification

Run the automated `unittest` suite (executes against an isolated in-memory SQLite database):

```powershell
python -m unittest discover -s tests -v
```

Current test coverage in [tests/test_app.py](tests/test_app.py) includes:
- Unauthenticated redirect behavior and open-redirect rejection (`https://`, `//`, `javascript:`)
- Secure registration (password length enforcement, ignoring injected `is_admin` flags)
- Cross-practitioner IDOR isolation (`404` on unauthorized client views, edits, measurements, and deletions)
- Prescription & billing boundary validation (`axis` `0°–180°`, `advance <= total`, full-settlement `remaining == 0.0`)
- Moroccan Dirham (`DH`) currency rendering and static asset serving

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask `2.3.3`, Flask-Login `0.6.2`, Flask-WTF `1.2.1`, WTForms `3.3.2` |
| **Data & ORM** | SQLAlchemy `2.1.10`, Flask-SQLAlchemy `3.1.1`, SQLite / MySQL (`PyMySQL`, `mysql-connector-python`) |
| **Currency & Config** | Babel `2.19.0`, python-dotenv `1.0.0`, Werkzeug `2.3.7` |
| **Frontend** | Jinja2 `3.1.6`, Bootstrap `5.1.3` & Icons, Vanilla ES6+, SVG Interactive Optics, Modern CSS (`oklch`, `light-dark`, `@view-transition`, `@property`, `:has`, `@container`, `@starting-style`) |
