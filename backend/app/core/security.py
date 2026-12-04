"""Password hashing and JWT issuance/validation (SEC-001, SEC-002).

Never log a plaintext password, a password hash, or a JWT value (SEC-008).
"""

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from passlib.context import CryptContext

from app.core.config import settings

# Same scheme/format as backend/app/database/seed.py — do not change
# independently of that module (TASK-002 seeded hashes must keep verifying).
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return _pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _pwd_context.verify(password, password_hash)


def create_access_token(user_id: int, role: str, expires_minutes: int | None = None) -> str:
    """Issue a signed JWT with `sub` (user id) and `role` claims (SEC-002)."""
    minutes = (
        expires_minutes if expires_minutes is not None else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT, raising `jwt.PyJWTError` subclasses on failure.

    Callers (api/dependencies.py) are responsible for mapping decode
    failures to HTTP 401 — this function does not know about HTTP.
    """
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
