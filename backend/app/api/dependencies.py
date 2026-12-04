"""Shared FastAPI dependencies: authentication and coarse-grained RBAC
(design/security-design.md §2). Must not implement feature-specific
business logic (design/architecture.md §2).
"""

from collections.abc import Callable
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, ForbiddenError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories import user_repository

_bearer_scheme = HTTPBearer(auto_error=False)

_INVALID_TOKEN_MESSAGE = "Could not validate credentials."


def get_current_user(
    db: Annotated[Session, Depends(get_db)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
) -> User:
    """Decode the bearer token, load the user, and reject inactive users.

    Raises AuthenticationError (mapped to 401) for a missing, invalid, or
    expired token, or a token referencing a user that no longer exists or
    is inactive.
    """
    if credentials is None:
        raise AuthenticationError(_INVALID_TOKEN_MESSAGE)

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise AuthenticationError(_INVALID_TOKEN_MESSAGE) from exc

    user_id = payload.get("sub")
    if user_id is None:
        raise AuthenticationError(_INVALID_TOKEN_MESSAGE)

    try:
        user = user_repository.get_by_id(db, int(user_id))
    except (TypeError, ValueError) as exc:
        raise AuthenticationError(_INVALID_TOKEN_MESSAGE) from exc
    if user is None or not user.is_active:
        raise AuthenticationError(_INVALID_TOKEN_MESSAGE)

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: UserRole) -> Callable[[User], User]:
    """Dependency factory: 403 if the current user's role is not in `roles`."""
    allowed = frozenset(roles)

    def _check(current_user: CurrentUser) -> User:
        if current_user.role not in allowed:
            raise ForbiddenError("You do not have permission to perform this action.")
        return current_user

    return _check
