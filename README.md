# VoltSlot India — EV Charging Station Finder & Slot Booking Portal

A full-stack **Python & Flask** web application built for the **Indian EV market**, enabling EV drivers (Tata Nexon.ev, Punch.ev, Curvv.ev, Mahindra BE 6, XEV 9e, XUV400, MG Windsor EV, ZS EV, Hyundai Creta Electric, BYD Atto 3) to search charging hubs, check live charger availability, and book charging slots, while station operators review, approve, or reject bookings.

---

## Technology Stack (Verified Against Codebase)

- **Backend:** Python 3.12, Flask 3.1
- **Database & ORM:** SQLite (`sqlite:///.../instance/ev_portal.db` configured in `app/config.py`) via **Flask-SQLAlchemy** & SQLAlchemy 2.0
- **Authentication & Role Access:** **Flask-Login** (`UserMixin`, `LoginManager`, `@login_required`, driver & operator roles)
- **Forms & CSRF Protection:** **Flask-WTF** + WTForms (`LoginForm`, `RegisterForm`, `BookingForm`, `OperatorDecisionForm`, `CSRFProtect`)
- **Frontend:** HTML5 Jinja2 templates, **Bootstrap 5.3** (`bootstrap@5.3.3` & `bootstrap-icons@1.11.3` in `app/templates/base.html`), custom **CSS3** (`app/static/css/style.css`), and vanilla **JavaScript** (`app/static/js/app.js`)
- **Testing:** **Pytest** (`tests/test_app.py`)
- **Version Control:** **Git** & **GitHub** ready (`.gitignore` and initialized Git repository)

---

## Features Implemented

1. **36 Seeded Indian EV Charging Stations (`app/seed.py`)**
   - Stored in SQLite across 6 Indian cities: **Bengaluru**, **Mumbai**, **Delhi NCR**, **Hyderabad**, **Pune**, and **Chennai** (6 stations per city).
   - Includes Indian CPOs (`Tata Power EZ Charge`, `Zeon Charging`, `Statiq`, `Jio-bp Pulse`, `Ather Grid`, `ChargeZone`), Indian connector standards (`CCS2`, `Type 2`, `Bharat DC-001`, `Bharat AC-001`, `CHAdeMO`), power (`7.4 kW`–`180 kW`), tariffs (`₹10.50`–`₹23.00/kWh`), and charger bay counts (`1`–`8`).

2. **Search, Filtering & Pagination Preserved in URL (`GET /`)**
   - Search by keyword (`q`), `city`, `connector`, minimum power (`min_power`), maximum tariff (`max_price` in `₹/kWh`), and sort order (`sort`), paginated at 6 stations per page (`page`).
   - All selected filters stay in the URL query string (e.g., `/?city=Bengaluru&connector=CCS2&min_power=60&max_price=21&page=1`), so refreshing the page or sharing the link keeps the exact results.

3. **Station Details & Slot Booking with Full-Capacity Refusal (`/stations/<id>`)**
   - Shows station specifications, hourly bay availability (`06:00`–`22:00`), existing bookings for the selected date, live JavaScript bay check (`/api/stations/<id>/slot-check`), and a CSRF-protected **Flask-WTF** `BookingForm`.
   - Overlapping active (`PENDING` and `APPROVED`) bookings are checked against `total_chargers`. If all chargers are already booked for that time window, the booking is refused with a clear alert message.

4. **Flask-Login Authentication & Operator Portal (`/login`, `/register`, `/my-bookings`, `/operator/`)**
   - **Drivers** can sign in or register to view their bookings and operator notes on `/my-bookings`.
   - **Station Operators** sign in with an operator role to access `/operator/`, view booking KPIs, filter bookings, and **Approve** or **Reject** bookings via a Bootstrap modal backed by a CSRF-protected `OperatorDecisionForm`. Rejecting a booking immediately frees that charger bay.

5. **Mobile & Desktop Responsive UI**
   - Built with Bootstrap 5 responsive navbar collapse, grid columns (`row-cols-1 row-cols-md-2 row-cols-lg-3`), collapsible mobile filter drawer, desktop table (`d-none d-md-block`), and mobile booking cards (`d-md-none`).

---

## Setup & Run Instructions

### 1. Create Virtual Environment & Install Dependencies

```bash
python -m venv .venv
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

*(Note: If Windows Application Control restricts Cython `.pyd` extensions, install SQLAlchemy as pure Python with `pip install --no-binary sqlalchemy SQLAlchemy==2.0.36`, which is already configured in `requirements.txt`.)*

### 2. Run the Flask Application

```bash
python run.py
```

Open `http://127.0.0.1:5000` in your browser. On first run, Flask automatically creates `instance/ev_portal.db` (SQLite) and seeds the 36 Indian stations, demo accounts, and sample bookings.

### 3. Demo Accounts (Pre-Seeded)

| Role | Email | Password | Access |
| :--- | :--- | :--- | :--- |
| **Station Operator** | `operator@voltslot.in` | `operator123` | `/operator/` (Approve / Reject bookings) |
| **EV Driver** | `driver@voltslot.in` | `driver123` | `/my-bookings` & pre-filled booking form |

### 4. Run Automated Tests (Pytest)

```bash
pytest -v
```

### 5. Push to GitHub

```bash
git status
git add screenshots/ README.md
git commit -m "Add application screenshots and documentation"
git push
```

---

## Screenshots

### Home Page
![VoltSlot India home page](screenshots/home-page.png)

### Sign In
![VoltSlot India sign-in page](screenshots/login-page.png)

### Station Listings
![EV charging station listings](screenshots/station-listing.png)

### My Bookings
![Driver charging bookings](screenshots/booking-page.png)

### Operator Dashboard
![Station operator dashboard](screenshots/operator-dashboard.png)

---

## Project Structure

```text
ev-charging-flask/
├── .gitignore
├── README.md
├── requirements.txt
├── run.py
├── screenshots/
│   ├── home-page.png
│   ├── login-page.png
│   ├── station-listing.png
│   ├── booking-page.png
│   └── operator-dashboard.png
├── app/
│   ├── __init__.py              # Flask app factory, SQLite init & seed
│   ├── config.py                # SQLite URI & Flask-WTF config
│   ├── extensions.py            # SQLAlchemy, LoginManager, CSRFProtect
│   ├── models.py                # User, Station, Booking ORM models
│   ├── forms.py                 # Flask-WTF forms
│   ├── seed.py                  # 36 Indian EV hubs, demo users & bookings
│   ├── services.py              # Filtering, overlap & capacity validation
│   ├── routes/
│   │   ├── main.py              # Search, station detail, booking, my-bookings
│   │   ├── auth.py              # Login, register, logout (Flask-Login)
│   │   └── operator.py          # Operator dashboard & approve/reject actions
│   ├── static/
│   │   ├── css/style.css        # Custom CSS3 styles
│   │   └── js/app.js            # Interactive slot picker & live availability
│   └── templates/
│       ├── base.html            # Bootstrap 5.3 layout & navbar
│       ├── index.html           # Station finder, filters & pagination
│       ├── station_detail.html  # Availability grid & booking form
│       ├── my_bookings.html     # Driver reservation tracker
│       ├── operator.html        # Operator approval/rejection console
│       ├── login.html           # Sign-in form with demo quick-fill
│       └── register.html        # Driver registration form
└── tests/
    └── test_app.py              # Pytest functional & integration tests
```

---

## Assumptions Made

1. **Both `PENDING` and `APPROVED` bookings hold charger capacity:** This prevents two drivers from booking the last remaining bay simultaneously while awaiting operator review. Rejecting a booking immediately frees that bay.
2. **Same-day slot windows:** Bookings use `YYYY-MM-DD` dates, 30-minute start intervals (`06:00`–`22:30`), and 30/60/90/120-minute durations ending by `24:00`.
3. **Tariffs in INR (`₹/kWh`):** Public charging prices reflect realistic Indian AC (`₹10.50`–`₹14/kWh`) and DC fast (`₹15`–`₹23/kWh`) tariffs.
4. **Pre-seeded full-capacity demo:** `Koramangala Sony Signal Fast Hub` (`stn-02`, Bengaluru, 2 chargers) has 2 overlapping bookings (`14:00–15:00`) for today's date, so trying to book `14:00–15:00` or `14:30–15:30` immediately demonstrates the refusal message.

---

## Sample Output

### Pytest Output (`pytest -v`)

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-8.3.4, pluggy-1.7.0
collected 5 items

tests/test_app.py::test_seeded_stations_and_pagination PASSED            [ 20%]
tests/test_app.py::test_url_filters_and_link_preservation PASSED         [ 40%]
tests/test_app.py::test_booking_refusal_when_all_chargers_booked_and_valid_booking PASSED [ 60%]
tests/test_app.py::test_flask_login_roles_and_operator_reject_frees_slot PASSED [ 80%]
tests/test_app.py::test_driver_registration_and_csrf_enabled PASSED      [100%]

============================== 5 passed in 3.85s ==============================
```

### Live Slot-Check JSON (`GET /api/stations/2/slot-check?start_time=14:00&duration=60`)

```json
{
  "valid": true,
  "date": "2026-12-12",
  "start_time": "14:00",
  "end_time": "15:00",
  "booked_chargers": 2,
  "free_chargers": 0,
  "total_chargers": 2,
  "is_full": true
}
```

