"""Authentication endpoint tests (TASK-003): login, current-user, token validation.

FR-001..FR-005, SEC-001, SEC-002.
"""

from datetime import UTC, datetime, timedelta

import jwt
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.security import JWT_ALGORITHM, hash_password
from app.models.enums import UserRole
from app.models.user import User


def _create_user(
    client: TestClient,
    email: str = "user@example.com",
    password: str = "Password123!",
    role: UserRole = UserRole.VIEWER,
    is_active: bool = True,
) -> User:
    db = client.session_factory()
    try:
        user = User(
            name="Test User",
            email=email,
            password_hash=hash_password(password),
            role=role,
            is_active=is_active,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


def test_valid_login_ac001(client: TestClient) -> None:  # TEST-001
    _create_user(client, email="valid@example.com", password="Password123!")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "valid@example.com", "password": "Password123!"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]
    assert body["user"]["email"] == "valid@example.com"
    assert "password" not in body["user"]
    assert "password_hash" not in body["user"]


def test_invalid_password_returns_401_ac002(client: TestClient) -> None:  # TEST-002
    _create_user(client, email="badpass@example.com", password="CorrectPass123!")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "badpass@example.com", "password": "WrongPass123!"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Invalid email or password."


def test_unknown_email_returns_same_generic_401(
    client: TestClient,
) -> None:  # TEST-002 (enumeration)
    bad_password_response = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "Whatever123!"},
    )

    assert bad_password_response.status_code == 401
    assert bad_password_response.json()["error"]["message"] == "Invalid email or password."


def test_inactive_user_login_rejected(client: TestClient) -> None:  # TEST-003
    _create_user(
        client,
        email="inactive@example.com",
        password="Password123!",
        is_active=False,
    )

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@example.com", "password": "Password123!"},
    )

    assert response.status_code == 401


def test_current_user_with_valid_token_ac003(client: TestClient) -> None:  # TEST-004
    _create_user(client, email="me@example.com", password="Password123!", role=UserRole.ADMIN)
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "me@example.com", "password": "Password123!"},
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "me@example.com"
    assert body["role"] == "ADMIN"
    assert "password_hash" not in body


def test_current_user_missing_token_returns_401(client: TestClient) -> None:  # TEST-005
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_current_user_invalid_token_returns_401(client: TestClient) -> None:  # TEST-005
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer not-a-real-token"},
    )

    assert response.status_code == 401


def test_current_user_expired_token_returns_401(client: TestClient) -> None:  # TEST-005
    user = _create_user(client, email="expired@example.com", password="Password123!")
    now = datetime.now(UTC)
    expired_token = jwt.encode(
        {
            "sub": str(user.id),
            "role": user.role.value,
            "iat": now - timedelta(minutes=120),
            "exp": now - timedelta(minutes=60),
        },
        settings.JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401
