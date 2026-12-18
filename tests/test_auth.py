"""Tests for registration, password handling, login and JWT authentication."""


def test_register_creates_employee_without_exposing_password_hash(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "New Employee",
            "email": "new.employee@example.com",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new.employee@example.com"
    assert body["role"] == "employee"
    assert "password" not in body
    assert "password_hash" not in body


def test_public_registration_cannot_choose_admin_role(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Attempted Admin",
            "email": "attempt@example.com",
            "password": "StrongPass123!",
            "role": "admin",
        },
    )

    # Pydantic ignores extra fields by default; the server still assigns Employee.
    assert response.status_code == 201
    assert response.json()["role"] == "employee"


def test_register_rejects_duplicate_email(client, registered_employee):
    response = client.post(
        "/auth/register",
        json={
            "name": "Duplicate User",
            "email": "employee1@example.com",
            "password": "AnotherPass123!",
        },
    )

    assert response.status_code == 409


def test_register_rejects_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Short Password",
            "email": "short@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_login_returns_bearer_access_token(client, registered_employee):
    response = client.post(
        "/auth/login",
        json={
            "email": "employee1@example.com",
            "password": "Employee123!",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["expires_in"] > 0


def test_login_rejects_wrong_password(client, registered_employee):
    response = client.post(
        "/auth/login",
        json={
            "email": "employee1@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "missing@example.com",
            "password": "SomePassword123!",
        },
    )

    assert response.status_code == 401


def test_me_returns_authenticated_user(client, employee_headers):
    response = client.get("/auth/me", headers=employee_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "employee1@example.com"
    assert response.json()["role"] == "employee"


def test_protected_endpoint_rejects_missing_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_protected_endpoint_rejects_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer definitely-not-a-jwt"},
    )
    assert response.status_code == 401
