"""Edge-case, seeding, health-check, and validation tests."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.event import Event
from app.models.user import User
from app.seed import seed_initial_data


def test_health_check(client: TestClient) -> None:
    """Health check endpoint returns ok."""
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_search_date_only_bounds_and_invalid_dates(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """Date-only YYYY-MM-DD query bounds work cleanly and malformed dates return 422."""
    target_dt = datetime.now(UTC) + timedelta(days=5)
    target_day = target_dt.date().isoformat()
    client.post(
        "/api/events",
        json={
            "event_code": "DATE-1",
            "name": "Day Filter Event",
            "venue": "Town Hall",
            "category": "conference",
            "date_time": target_dt.isoformat(),
            "ticket_price": 30.0,
            "seats_available": 25,
        },
        headers=admin_headers,
    )

    found = client.get(
        "/api/events/search",
        params={"start_date": target_day, "end_date": target_day},
        headers=user_headers,
    )
    assert found.status_code == 200
    assert [e["event_code"] for e in found.json()] == ["DATE-1"]

    bad_start = client.get(
        "/api/events/search",
        params={"start_date": "not-a-date"},
        headers=user_headers,
    )
    assert bad_start.status_code == 422

    bad_end = client.get(
        "/api/events/search",
        params={"end_date": "2026-99-99"},
        headers=user_headers,
    )
    assert bad_end.status_code == 422


def test_not_found_and_cascade_delete_event_with_bookings(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """Missing event/booking IDs return 404, and deleting a booked event cascades cleanly."""
    assert client.post("/api/events/9999/book", json={"tickets": 1}, headers=user_headers).status_code == 404
    assert client.post("/api/events/9999/add-seats", json={"seats": 10}, headers=admin_headers).status_code == 404
    assert client.post("/api/bookings/9999/cancel", headers=user_headers).status_code == 404

    dt = (datetime.now(UTC) + timedelta(days=4)).isoformat()
    created = client.post(
        "/api/events",
        json={
            "event_code": "CASC-1",
            "name": "Cascade Show",
            "venue": "Hall B",
            "category": "theatre",
            "date_time": dt,
            "ticket_price": 40.0,
            "seats_available": 20,
        },
        headers=admin_headers,
    ).json()

    client.post(f"/api/events/{created['id']}/book", json={"tickets": 2}, headers=user_headers)
    del_res = client.delete(f"/api/events/{created['id']}", headers=admin_headers)
    assert del_res.status_code == 200
    assert client.get("/api/bookings/me", headers=user_headers).json() == []


def test_seed_initial_data_is_idempotent(client: TestClient, db_session: Session) -> None:
    """Running seed_initial_data multiple times does not duplicate admin or sample events."""
    from app.core.config import settings

    seed_initial_data(db_session)
    seed_initial_data(db_session)

    admin_count = db_session.scalar(select(func.count(User.id)).where(User.role == "admin"))
    event_count = db_session.scalar(select(func.count(Event.id)))
    assert admin_count == 1
    assert event_count == 6

    login_res = client.post(
        "/api/auth/login",
        json={"email": settings.admin_email, "password": settings.admin_password},
    )
    assert login_res.status_code == 200
    assert login_res.json()["user"]["role"] == "admin"
