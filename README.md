# EventHub — Event Ticket Booking System

A full-stack **Event Ticket Booking System** built with a **Python (FastAPI + SQLAlchemy + SQLite)** backend and a **React + Vite + Tailwind CSS** single-page application (SPA), developed using **Test-Driven Development (TDD)** and clean **SOLID** architecture.

---

## Key Features

### Backend REST API (FastAPI + SQLite)
- **JWT Authentication & RBAC**: User registration (`POST /api/auth/register`), login (`POST /api/auth/login`), and profile lookup (`GET /api/auth/me`) using `bcrypt` password hashing and `PyJWT` bearer tokens. Public registration always assigns the `user` role; admin endpoints enforce `require_admin`.
- **Event Management (Protected)**:
  - `POST /api/events` (Admin only): Create an event with a unique `event_code`.
  - `GET /api/events`: List upcoming events sorted chronologically.
  - `GET /api/events/search`: Multi-criteria filtering by `name`, `venue`, `category`, date range (`start_date`, `end_date`), and price range (`min_price`, `max_price`).
  - `PUT /api/events/{id}` (Admin only): Update event details while enforcing unique event codes.
  - `DELETE /api/events/{id}` (Admin only): Delete an event cleanly.
- **Bookings & Seat Inventory (Protected)**:
  - `POST /api/events/{id}/book`: Reserve whole-number ticket counts (`>= 1`) with atomic seat deduction, past-event rejection, and locked `total_price` (`ticket_price * tickets` at booking time).
  - `POST /api/events/{id}/add-seats` (Admin only): Release additional seats (`>= 1`).
  - `GET /api/bookings/me`: List the authenticated user's bookings with event snapshots.
  - `POST /api/bookings/{id}/cancel`: Owner-only cancellation before event start time, restoring seats and preventing double cancellation.
- **Persistent Database**: Uses a file-backed SQLite database (`backend/event_booking.db`, configurable via `DATABASE_URL`) with automatic schema creation and idempotent initial seeding (`app/seed.py`).

### Frontend SPA (React + Tailwind CSS)
- **Sign In & Registration** with clear validation feedback and a one-click evaluator quick-fill for the seeded Admin account.
- **Upcoming Events Dashboard** with live event/seat counters, category badges, and disabled **Sold Out** / **Event Started** buttons.
- **Search & Filter Panel** for name, venue, category, date range, and price range.
- **Interactive Booking Modal** with quantity stepper and live total price calculation.
- **My Bookings Page** showing reservation status (`confirmed` / `cancelled`), locked price, and **Cancel** action for eligible bookings.
- **Admin Console** for creating, editing, deleting events, and adding seats.

---

## Project Structure

```text
event management/
├── backend/
│   ├── app/
│   │   ├── core/          # Config, SQLAlchemy engine, bcrypt/JWT security, UTCDateTime
│   │   ├── models/        # User, Event, Booking ORM models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── services/      # AuthService, EventService, BookingService (SOLID boundaries)
│   │   ├── routers/       # /api/auth, /api/events, /api/bookings endpoints
│   │   ├── dependencies.py
│   │   ├── seed.py
│   │   └── main.py
│   ├── tests/             # pytest suite (auth, events, bookings, edge cases)
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/           # Fetch API client & token management
│   │   ├── components/    # Navbar, AuthView, EventCard, EventFilters, Modals, AdminConsoleView
│   │   ├── utils/         # Currency, date, and category helpers
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docs/
│   └── screenshots/
├── TEST_REPORT.md
└── README.md
```

---

## Local Setup & Running the Application

### Prerequisites
- **Python 3.11+** (verified on Python 3.13.17)
- **Node.js 20+** and **npm** (verified on Node v24.19.0 / npm 12.0.2)

### 1. Backend Setup & Run
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Backend API runs at `http://127.0.0.1:8000` (interactive OpenAPI docs at `http://127.0.0.1:8000/docs`).
- On first startup, `app/seed.py` creates `backend/event_booking.db`, seeds 6 upcoming sample events, and seeds the default Admin user:
  - **Email:** `admin@eventhub.com`
  - **Password:** `Admin@123`

### 2. Frontend Setup & Run
Open a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
- Frontend SPA runs at `http://127.0.0.1:5173` and proxies `/api/*` requests to `http://127.0.0.1:8000`.

### 3. Running Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```
See [TEST_REPORT.md](TEST_REPORT.md) for the full test run and coverage breakdown (**23 passed, 97% statement coverage**).

### Deploy to Vercel

The root `vercel.json` builds the Vite frontend and routes `/api/*` to the FastAPI function in `api/index.py`. The production backend requires an external PostgreSQL database; Vercel's filesystem is ephemeral, so the local SQLite database is not suitable for deployed bookings.

1. Import this GitHub repository into Vercel and leave the project root set to the repository root.
2. Add these environment variables in **Project Settings → Environment Variables** for Production (and Preview if needed):
   - `DATABASE_URL`: PostgreSQL connection URL from your database provider.
   - `JWT_SECRET_KEY`: a unique, random secret of at least 32 characters.
   - `DEFAULT_ADMIN_PASSWORD`: a strong password for the seeded administrator.
   - Optionally set `DEFAULT_ADMIN_EMAIL` and `DEFAULT_ADMIN_NAME`.
3. Deploy. Vercel builds `frontend/` and serves API requests from the same origin; no `VITE_API_BASE_URL` is needed.

Do not use the development admin password or the default JWT key in a deployed environment. Configure a persistent PostgreSQL provider before deploying; otherwise the backend will not have durable production data.

---

## Screenshots

### Sign In & Registration
![Sign In](docs/screenshots/login.png)

### Upcoming Events Dashboard & Search Filters
![Upcoming Events Dashboard](docs/screenshots/dashboard.png)

### My Bookings & Ticket Cancellation
![My Bookings](docs/screenshots/my-bookings.png)

### Admin Console — Event Inventory Management
![Admin Console](docs/screenshots/admin-console.png)

---

## My AI Usage

### AI Tools Used
- **Google Antigravity (Gemini)**: Used as an agentic coding assistant inside the workspace for architecture planning, TDD test authoring, backend/frontend implementation, debugging, and end-to-end verification.

### How AI Was Used
1. **TDD Workflow & Test Authoring**: Designed failing `pytest` suites first (`test_auth.py`, `test_events.py`, `test_bookings.py`) before implementing each FastAPI service and router, preserving a clear Red → Green → Refactor commit sequence.
2. **Backend Architecture & Edge Cases**: Generated initial SQLAlchemy models, Pydantic v2 schemas, and service classes, then iteratively refined them to handle SQLite UTC datetime persistence (`UTCDateTime`), atomic seat updates to prevent overselling, and `YYYY-MM-DD` upper-bound date filtering.
3. **Environment & Live Verification Debugging**: Diagnosed a Windows Application Control block on SQLAlchemy 2.1's Cython extension (resolving by pinning `sqlalchemy>=2.0.35,<2.1.0`) and caught an `email-validator` rejection of `.local` domains on the seeded admin email during live browser testing.
4. **Frontend UI Implementation**: Built the responsive React + Tailwind CSS SPA (`AuthView`, `EventFilters`, `EventCard`, `BookTicketsModal`, `MyBookingsView`, `AdminConsoleView`) and verified all user and admin flows against the live API.

### Reflection on Workflow Impact
Using AI significantly accelerated boilerplate creation across routers, Pydantic schemas, and React components, allowing more focus on domain invariants (booking price locking, seat restoration on cancellation, strict whole-number validation, and RBAC separation) and thorough end-to-end verification. Every generated module was validated with automated `pytest` assertions and live browser checks rather than accepted blindly.
