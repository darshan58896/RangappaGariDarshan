"""Tests for event CRUD, RBAC permissions, unique event codes, and search."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient


def _future_iso(days: int = 10) -> str:
    return (datetime.now(UTC) + timedelta(days=days)).isoformat()


def _past_iso(days: int = 3) -> str:
    return (datetime.now(UTC) - timedelta(days=days)).isoformat()


def test_events_endpoints_require_authentication(client: TestClient) -> None:
    """Unauthenticated callers cannot access protected event endpoints."""
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events/search").status_code == 401
    assert (
        client.post(
            "/api/events",
            json={
                "event_code": "EVT-001",
                "name": "Rock Night",
                "venue": "Arena",
                "category": "concert",
                "date_time": _future_iso(),
                "ticket_price": 50.0,
                "seats_available": 100,
            },
        ).status_code
        == 401
    )


def test_create_event_admin_only(
    client: TestClient,
    user_headers: dict[str, str],
    admin_headers: dict[str, str],
) -> None:
    """Only admin users can create events; standard users receive 403."""
    payload = {
        "event_code": "CONF-2026",
        "name": "PyCon Summit",
        "venue": "Convention Center",
        "category": "conference",
        "date_time": _future_iso(15),
        "ticket_price": 120.0,
        "seats_available": 200,
    }
    forbidden = client.post("/api/events", json=payload, headers=user_headers)
    assert forbidden.status_code == 403

    created = client.post("/api/events", json=payload, headers=admin_headers)
    assert created.status_code == 201
    data = created.json()
    assert data["id"] is not None
    assert data["event_code"] == "CONF-2026"
    assert data["name"] == "PyCon Summit"
    assert data["venue"] == "Convention Center"
    assert data["category"] == "conference"
    assert data["ticket_price"] == 120.0
    assert data["seats_available"] == 200


def test_duplicate_event_code_rejected_on_create_and_update(
    client: TestClient,
    admin_headers: dict[str, str],
) -> None:
    """No two events may share an event_code when creating or updating."""
    first = client.post(
        "/api/events",
        json={
            "event_code": "UNIQ-1",
            "name": "Jazz Evening",
            "venue": "Blue Hall",
            "category": "concert",
            "date_time": _future_iso(5),
            "ticket_price": 45.0,
            "seats_available": 80,
        },
        headers=admin_headers,
    )
    assert first.status_code == 201

    duplicate = client.post(
        "/api/events",
        json={
            "event_code": "UNIQ-1",
            "name": "Another Show",
            "venue": "Other Hall",
            "category": "theatre",
            "date_time": _future_iso(8),
            "ticket_price": 30.0,
            "seats_available": 50,
        },
        headers=admin_headers,
    )
    assert duplicate.status_code == 409
    assert "event code" in duplicate.json()["detail"].lower()

    second = client.post(
        "/api/events",
        json={
            "event_code": "UNIQ-2",
            "name": "Comedy Hour",
            "venue": "Laugh Club",
            "category": "theatre",
            "date_time": _future_iso(9),
            "ticket_price": 25.0,
            "seats_available": 60,
        },
        headers=admin_headers,
    )
    assert second.status_code == 201
    second_id = second.json()["id"]

    # Updating second event to collide with first event's code fails.
    conflict_update = client.put(
        f"/api/events/{second_id}",
        json={"event_code": "UNIQ-1"},
        headers=admin_headers,
    )
    assert conflict_update.status_code == 409

    # Updating second event while keeping its own code succeeds.
    ok_update = client.put(
        f"/api/events/{second_id}",
        json={"event_code": "UNIQ-2", "name": "Comedy Gala"},
        headers=admin_headers,
    )
    assert ok_update.status_code == 200
    assert ok_update.json()["name"] == "Comedy Gala"


def test_list_upcoming_events_excludes_past_and_sorts_chronologically(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """GET /api/events returns only upcoming events sorted by date_time ascending."""
    client.post(
        "/api/events",
        json={
            "event_code": "PAST-1",
            "name": "Past Concert",
            "venue": "Old Hall",
            "category": "concert",
            "date_time": _past_iso(2),
            "ticket_price": 20.0,
            "seats_available": 40,
        },
        headers=admin_headers,
    )
    client.post(
        "/api/events",
        json={
            "event_code": "FUT-LATER",
            "name": "Later Sports Match",
            "venue": "Stadium",
            "category": "sports",
            "date_time": _future_iso(20),
            "ticket_price": 75.0,
            "seats_available": 300,
        },
        headers=admin_headers,
    )
    client.post(
        "/api/events",
        json={
            "event_code": "FUT-SOON",
            "name": "Soon Theatre Play",
            "venue": "Grand Theatre",
            "category": "theatre",
            "date_time": _future_iso(3),
            "ticket_price": 55.0,
            "seats_available": 120,
        },
        headers=admin_headers,
    )

    response = client.get("/api/events", headers=user_headers)
    assert response.status_code == 200
    events = response.json()
    codes = [e["event_code"] for e in events]
    assert codes == ["FUT-SOON", "FUT-LATER"]


def test_search_events_by_filters(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """GET /api/events/search supports name, venue, category, date range, and price range."""
    d1 = _future_iso(4)
    d2 = _future_iso(12)
    d3 = _future_iso(25)

    client.post(
        "/api/events",
        json={
            "event_code": "SRC-1",
            "name": "Indie Rock Live",
            "venue": "Madison Hall",
            "category": "concert",
            "date_time": d1,
            "ticket_price": 40.0,
            "seats_available": 100,
        },
        headers=admin_headers,
    )
    client.post(
        "/api/events",
        json={
            "event_code": "SRC-2",
            "name": "AI Developers Conf",
            "venue": "Tech Park",
            "category": "conference",
            "date_time": d2,
            "ticket_price": 150.0,
            "seats_available": 250,
        },
        headers=admin_headers,
    )
    client.post(
        "/api/events",
        json={
            "event_code": "SRC-3",
            "name": "Championship Finals",
            "venue": "National Stadium",
            "category": "sports",
            "date_time": d3,
            "ticket_price": 90.0,
            "seats_available": 500,
        },
        headers=admin_headers,
    )

    by_name = client.get("/api/events/search?name=rock", headers=user_headers)
    assert by_name.status_code == 200
    assert [e["event_code"] for e in by_name.json()] == ["SRC-1"]

    by_venue = client.get("/api/events/search?venue=park", headers=user_headers)
    assert [e["event_code"] for e in by_venue.json()] == ["SRC-2"]

    by_category = client.get("/api/events/search?category=sports", headers=user_headers)
    assert [e["event_code"] for e in by_category.json()] == ["SRC-3"]

    by_price = client.get(
        "/api/events/search?min_price=50&max_price=120",
        headers=user_headers,
    )
    assert [e["event_code"] for e in by_price.json()] == ["SRC-3"]

    start_range = (datetime.now(UTC) + timedelta(days=10)).isoformat()
    end_range = (datetime.now(UTC) + timedelta(days=20)).isoformat()
    by_date = client.get(
        "/api/events/search",
        params={"start_date": start_range, "end_date": end_range},
        headers=user_headers,
    )
    assert [e["event_code"] for e in by_date.json()] == ["SRC-2"]


def test_update_and_delete_event_admin_only(
    client: TestClient,
    admin_headers: dict[str, str],
    user_headers: dict[str, str],
) -> None:
    """Admin can update and delete events; regular users get 403; missing IDs give 404."""
    created = client.post(
        "/api/events",
        json={
            "event_code": "DEL-1",
            "name": "Temp Show",
            "venue": "Studio A",
            "category": "theatre",
            "date_time": _future_iso(6),
            "ticket_price": 35.0,
            "seats_available": 50,
        },
        headers=admin_headers,
    )
    event_id = created.json()["id"]

    assert (
        client.put(
            f"/api/events/{event_id}",
            json={"name": "Hacked"},
            headers=user_headers,
        ).status_code
        == 403
    )
    assert client.delete(f"/api/events/{event_id}", headers=user_headers).status_code == 403

    updated = client.put(
        f"/api/events/{event_id}",
        json={"name": "Updated Show", "ticket_price": 42.5},
        headers=admin_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated Show"
    assert updated.json()["ticket_price"] == 42.5

    deleted = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert deleted.status_code == 200

    missing_delete = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert missing_delete.status_code == 404
