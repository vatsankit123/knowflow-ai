"""Direct tests for security controls not otherwise asserted (TASK-009; SEC-001, SEC-008)."""

from fastapi.testclient import TestClient

from app.core.security import hash_password, verify_password
from app.models.enums import UserRole
from app.models.user import User

PLAINTEXT = "SuperSecret-Passw0rd!"


def test_passwords_are_stored_hashed_never_returned_sec001(client: TestClient) -> None:
    db = client.session_factory()
    try:
        db.add(
            User(
                name="Hash Check",
                email="hash@check.test",
                password_hash=hash_password(PLAINTEXT),
                role=UserRole.VIEWER,
            )
        )
        db.commit()
        stored = db.query(User).filter_by(email="hash@check.test").one().password_hash
    finally:
        db.close()

    assert stored != PLAINTEXT
    assert PLAINTEXT not in stored
    assert stored.startswith("$2")  # bcrypt
    assert verify_password(PLAINTEXT, stored)

    login = client.post(
        "/api/v1/auth/login", json={"email": "hash@check.test", "password": PLAINTEXT}
    )
    assert login.status_code == 200
    assert "password" not in login.text.lower()
    assert "$2" not in login.text


def test_login_failure_log_never_contains_password_sec008(client: TestClient, caplog) -> None:
    attempted_password = "Attempted-Wrong-Passw0rd!"
    with caplog.at_level("DEBUG"):
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "nobody@check.test", "password": attempted_password},
        )

    assert response.status_code == 401
    assert attempted_password not in caplog.text
