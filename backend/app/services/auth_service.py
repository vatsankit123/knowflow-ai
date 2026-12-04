"""Authentication business logic (design/security-design.md §1).

A single generic AuthenticationError is raised for unknown email, wrong
password, and inactive user so the route always returns the same 401
message — never revealing which case occurred (prevents enumeration).
"""

import logging

from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.repositories import user_repository

logger = logging.getLogger(__name__)

_GENERIC_MESSAGE = "Invalid email or password."


def authenticate(db: Session, email: str, password: str) -> tuple[User, str]:
    """Verify credentials and return (user, access_token) or raise AuthenticationError."""
    user = user_repository.get_by_email(db, email)

    if user is None or not verify_password(password, user.password_hash) or not user.is_active:
        logger.info("login_failed email=%s", email)
        raise AuthenticationError(_GENERIC_MESSAGE)

    logger.info("login_succeeded user_id=%s", user.id)
    token = create_access_token(user_id=user.id, role=user.role.value)
    return user, token
