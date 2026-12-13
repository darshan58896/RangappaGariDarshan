"""Tests for ticket booking, seat management, and cancellation rules."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient


def _create_event(
    client: TestClient,
    admin_headers: dict[str, str],
    *,
    code: str = "BOOK-1",
    days_offset: int = 7,
    price: float = 50.0,
    seats: int = 10,
) -> dict:
    dt = (datetime.now(UTC) + timedelta(days=days_offset)).isoformat()
    response = client.post(
        "/api/events",
        json={
            "event_code": code,
            "name": f"Event {code}",
            "venue": "Main Arena",
            "category": "concert",
            "date_time": dt,
            "ticket_price": price,
            "seats_available": seats,
        },
        headers=admin_headers,
    )
    assert response.status_code == 201
    return response.json()


def test_book_tickets_success_decreases_seats_and_records_total_price(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """Booking tickets persists the booking record, computes total_price, and deducts seats."""
    event = _create_event(client, admin_headers, code="CON-100", price=42.5, seats=10)

    booking_res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers=user_headers,
    )
    assert booking_res.status_code == 201
    booking = booking_res.json()
    assert booking["event_id"] == event["id"]
    assert booking["tickets"] == 3
    assert booking["total_price"] == 127.5
    assert booking["status"] == "confirmed"
    assert booking["booked_at"] is not None
    assert booking["event"]["event_code"] == "CON-100"

    # Admin updates event ticket price later; existing booking total_price remains locked.
    client.put(
        f"/api/events/{event['id']}",
        json={"ticket_price": 99.0},
        headers=admin_headers,
    )

    my_bookings = client.get("/api/bookings/me", headers=user_headers)
    assert my_bookings.status_code == 200
    items = my_bookings.json()
    assert len(items) == 1
    assert items[0]["total_price"] == 127.5

    # Verify event seats_available decreased from 10 to 7.
    events_list = client.get("/api/events", headers=user_headers).json()
    matched = next(e for e in events_list if e["id"] == event["id"])
    assert matched["seats_available"] == 7


def test_book_invalid_ticket_counts_rejected_without_changing_seats(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """Zero, negative, fractional, boolean, and over-capacity bookings are rejected."""
    event = _create_event(client, admin_headers, code="VAL-1", seats=5)

    for bad_payload in [
        {"tickets": 0},
        {"tickets": -2},
        {"tickets": 1.5},
        {"tickets": True},
        {"tickets": 6},
    ]:
        res = client.post(
            f"/api/events/{event['id']}/book",
            json=bad_payload,
            headers=user_headers,
        )
        assert res.status_code in (400, 422), f"Expected rejection for {bad_payload}"

    events_list = client.get("/api/events", headers=user_headers).json()
    matched = next(e for e in events_list if e["id"] == event["id"])
    assert matched["seats_available"] == 5


def test_book_past_event_rejected(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """An event whose date_time has already passed cannot be booked."""
    past_event = _create_event(client, admin_headers, code="PAST-BOOK", days_offset=-2, seats=20)
    res = client.post(
        f"/api/events/{past_event['id']}/book",
        json={"tickets": 2},
        headers=user_headers,
    )
    assert res.status_code == 400
    assert "past" in res.json()["detail"].lower() or "started" in res.json()["detail"].lower()


def test_add_seats_admin_only(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """Only admins can add seats; regular users receive 403 and invalid counts fail."""
    event = _create_event(client, admin_headers, code="SEATS-1", seats=10)

    forbidden = client.post(
        f"/api/events/{event['id']}/add-seats",
        json={"seats": 25},
        headers=user_headers,
    )
    assert forbidden.status_code == 403

    invalid = client.post(
        f"/api/events/{event['id']}/add-seats",
        json={"seats": 0},
        headers=admin_headers,
    )
    assert invalid.status_code == 422

    added = client.post(
        f"/api/events/{event['id']}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )
    assert added.status_code == 200
    assert added.json()["seats_available"] == 60


def test_cancel_booking_rules(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
    second_user_headers: dict[str, str],
) -> None:
    """Only booking owner can cancel before start; returns seats; cannot cancel twice."""
    event = _create_event(client, admin_headers, code="CXL-1", seats=15)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 4},
        headers=user_headers,
    ).json()
    booking_id = booking["id"]

    # Another user cannot cancel someone else's booking.
    other_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=second_user_headers,
    )
    assert other_cancel.status_code == 403

    # Owner cancels booking; seats return from 11 to 15.
    cancelled = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers,
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    events_list = client.get("/api/events", headers=user_headers).json()
    matched = next(e for e in events_list if e["id"] == event["id"])
    assert matched["seats_available"] == 15

    # Cannot cancel the same booking twice.
    double_cancel = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers,
    )
    assert double_cancel.status_code == 400
    assert "already cancelled" in double_cancel.json()["detail"].lower()


def test_cannot_cancel_after_event_starts(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """A booking cannot be cancelled once the event start time has passed."""
    event = _create_event(client, admin_headers, code="STARTED-1", days_offset=2, seats=10)
    booking = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 2},
        headers=user_headers,
    ).json()

    # Move event date_time into the past to simulate event having started.
    past_dt = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    client.put(
        f"/api/events/{event['id']}",
        json={"date_time": past_dt},
        headers=admin_headers,
    )

    late_cancel = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=user_headers,
    )
    assert late_cancel.status_code == 400
    assert "started" in late_cancel.json()["detail"].lower()
