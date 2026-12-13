"""Tests for user registration, login, and JWT authentication."""

from fastapi.testclient import TestClient


def test_register_user_success(client: TestClient) -> None:
    """Registering a valid user creates the account and returns a JWT."""
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Johnson",
            "email": "alice@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str) and len(data["access_token"]) > 20
    assert data["user"]["email"] == "alice@example.com"
    assert data["user"]["name"] == "Alice Johnson"
    assert data["user"]["role"] == "user"
    assert "password" not in data["user"]
    assert "password_hash" not in data["user"]


def test_register_duplicate_email_rejected(client: TestClient) -> None:
    """Registering with an existing email (case-insensitive) fails with 409."""
    payload = {
        "name": "Alice",
        "email": "alice@example.com",
        "password": "Password123!",
    }
    first = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Two",
            "email": "ALICE@example.com",
            "password": "Password456!",
        },
    )
    assert second.status_code == 409
    assert "already registered" in second.json()["detail"].lower()


def test_register_invalid_payload_rejected(client: TestClient) -> None:
    """Invalid email, empty name, or short password returns 422."""
    bad_email = client.post(
        "/api/auth/register",
        json={"name": "Bob", "email": "not-an-email", "password": "Password123!"},
    )
    assert bad_email.status_code == 422

    short_pw = client.post(
        "/api/auth/register",
        json={"name": "Bob", "email": "bob@example.com", "password": "123"},
    )
    assert short_pw.status_code == 422


def test_register_ignores_privilege_escalation_role(client: TestClient) -> None:
    """Public registration always assigns the standard 'user' role."""
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Sneaky User",
            "email": "sneaky@example.com",
            "password": "Password123!",
            "role": "admin",
        },
    )
    assert response.status_code == 201
    assert response.json()["user"]["role"] == "user"


def test_login_success(client: TestClient) -> None:
    """Registered user can log in and obtain a valid JWT token."""
    client.post(
        "/api/auth/register",
        json={
            "name": "Charlie",
            "email": "charlie@example.com",
            "password": "SecretPass99!",
        },
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "charlie@example.com", "password": "SecretPass99!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]
    assert data["user"]["email"] == "charlie@example.com"


def test_login_invalid_credentials_rejected(client: TestClient) -> None:
    """Login with wrong password or unknown email returns 401."""
    client.post(
        "/api/auth/register",
        json={
            "name": "Charlie",
            "email": "charlie@example.com",
            "password": "SecretPass99!",
        },
    )
    wrong_pw = client.post(
        "/api/auth/login",
        json={"email": "charlie@example.com", "password": "WrongPassword"},
    )
    assert wrong_pw.status_code == 401

    unknown_user = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "SecretPass99!"},
    )
    assert unknown_user.status_code == 401


def test_auth_me_requires_valid_token(client: TestClient) -> None:
    """GET /api/auth/me requires a valid bearer token."""
    no_token = client.get("/api/auth/me")
    assert no_token.status_code == 401

    bad_token = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )
    assert bad_token.status_code == 401

    reg = client.post(
        "/api/auth/register",
        json={
            "name": "Dana",
            "email": "dana@example.com",
            "password": "Password123!",
        },
    )
    token = reg.json()["access_token"]
    me_res = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "dana@example.com"
