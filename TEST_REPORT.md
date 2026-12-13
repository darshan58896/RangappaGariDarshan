# Backend Test & Coverage Report

**Command Executed:**
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```

**Environment:**
- OS: Windows (win32)
- Python: 3.13.17
- Test Framework: `pytest` 9.2.0 (`pytest-cov` 7.1.0)
- Database Isolation: Persistent file-backed SQLite (`tmp_path / "test_event_booking.db"`) per test case

## Summary

- **Total Tests:** 23
- **Passed:** 23
- **Failed:** 0
- **Skipped:** 0
- **Total Statement Coverage:** 97% (527 statements, 18 missed)

## Test Cases Executed

### `tests/test_auth.py` (7/7 Passed)
- `test_register_user_success`: Verifies user creation, JWT token issuance, and omission of password hashes.
- `test_register_duplicate_email_rejected`: Confirms case-insensitive duplicate emails return `409 Conflict`.
- `test_register_invalid_payload_rejected`: Confirms invalid emails and short passwords return `422`.
- `test_register_ignores_privilege_escalation_role`: Confirms public signup always assigns the `user` role.
- `test_login_success`: Verifies valid login returns a signed JWT bearer token and user payload.
- `test_login_invalid_credentials_rejected`: Confirms wrong password or unknown email returns `401 Unauthorized`.
- `test_auth_me_requires_valid_token`: Confirms missing or malformed tokens are rejected with `401` and valid tokens return the authenticated user.

### `tests/test_events.py` (6/6 Passed)
- `test_events_endpoints_require_authentication`: Confirms protected `/api/events` endpoints reject unauthenticated requests with `401`.
- `test_create_event_admin_only`: Confirms standard users receive `403 Forbidden` while admins can create events (`201`).
- `test_duplicate_event_code_rejected_on_create_and_update`: Confirms unique `event_code` enforcement (`409`) on both creation and update, while allowing an event to retain its own code.
- `test_list_upcoming_events_excludes_past_and_sorts_chronologically`: Confirms `GET /api/events` excludes past events and sorts ascending by `date_time`.
- `test_search_events_by_filters`: Verifies filtering by `name`, `venue`, `category`, `min_price`/`max_price`, and `start_date`/`end_date`.
- `test_update_and_delete_event_admin_only`: Confirms admin-only update/delete and `404` on missing events.

### `tests/test_bookings.py` (6/6 Passed)
- `test_book_tickets_success_decreases_seats_and_records_total_price`: Confirms seat deduction, `total_price` calculation locked at booking time even after subsequent price changes, and `GET /api/bookings/me`.
- `test_book_invalid_ticket_counts_rejected_without_changing_seats`: Confirms `0`, `-2`, `1.5`, `True`, and over-capacity ticket counts fail without altering `seats_available`.
- `test_book_past_event_rejected`: Confirms past events cannot be booked (`400`).
- `test_add_seats_admin_only`: Confirms `POST /api/events/:id/add-seats` requires admin privileges and rejects non-positive counts.
- `test_cancel_booking_rules`: Confirms ownership enforcement (`403` for other users), seat restoration, `cancelled` status update, and prevention of double cancellation (`400`).
- `test_cannot_cancel_after_event_starts`: Confirms bookings cannot be cancelled once the event start time has passed (`400`).

### `tests/test_edge_cases.py` (4/4 Passed)
- `test_health_check`: Confirms `GET /api/health` returns `{"status": "ok"}`.
- `test_search_date_only_bounds_and_invalid_dates`: Verifies `YYYY-MM-DD` date bounds cover the full day and invalid dates return `422`.
- `test_not_found_and_cascade_delete_event_with_bookings`: Confirms `404` on nonexistent IDs and clean cascade deletion when deleting a booked event.
- `test_seed_initial_data_is_idempotent`: Verifies seeding creates 1 admin and 6 events idempotently and confirms the seeded admin can authenticate via `/api/auth/login`.

## Coverage Breakdown

```text
Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
app\__init__.py                       0      0   100%
app\core\__init__.py                  0      0   100%
app\core\config.py                   13      0   100%
app\core\database.py                 22      7    68%   19-21, 36-40
app\core\security.py                 17      0   100%
app\core\time_utils.py               30      3    90%   39, 43, 47
app\dependencies.py                  25      1    96%   36
app\main.py                          25      5    80%   19-24
app\models\__init__.py                4      0   100%
app\models\booking.py                17      0   100%
app\models\event.py                  18      0   100%
app\models\user.py                   14      0   100%
app\routers\__init__.py               0      0   100%
app\routers\auth.py                  17      0   100%
app\routers\bookings.py              25      0   100%
app\routers\events.py                29      0   100%
app\schemas\__init__.py               0      0   100%
app\schemas\auth.py                  31      1    97%   30
app\schemas\booking.py               17      0   100%
app\schemas\event.py                 50      1    98%   14
app\seed.py                          18      0   100%
app\services\__init__.py              0      0   100%
app\services\auth_service.py         27      0   100%
app\services\booking_service.py      53      0   100%
app\services\event_service.py        75      0   100%
---------------------------------------------------------------
TOTAL                               527     18    97%
```

## Live End-to-End Browser Verification

- Verified `http://127.0.0.1:5173` against live FastAPI backend at `http://127.0.0.1:8000` with zero console or HTTP errors:
  - Admin sign-in (`admin@eventhub.com`)
  - Dashboard rendering all 6 seeded events and disabled `"Sold Out"` state for 0-seat event
  - Category filtering (`Concert`) and filter reset
  - Booking 2 tickets (`$158.00`), live seat decrement (`120 -> 118`), and toast confirmation
  - `My Bookings` listing and cancellation (`confirmed -> cancelled`, restoring seats `118 -> 120`)
  - `Admin Console` inventory table with `Add Event`, `Seats`, `Edit`, and `Delete` actions
