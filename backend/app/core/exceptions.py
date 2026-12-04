"""Domain exception hierarchy, mapped to HTTP responses by main.py (SEC-006).

Later tasks raise these from services; routes must not build HTTP
responses directly from business logic (see design/architecture.md §2).
"""


class AppError(Exception):
    """Base class for all domain/business errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class AuthenticationError(AppError):
    """Missing, invalid, or expired credentials/token (SEC-001, SEC-002).

    A single shared message/class is used for unknown email, wrong
    password, inactive user, and invalid/expired token so callers cannot
    distinguish failure reasons (prevents user enumeration).
    """


class NotFoundError(AppError):
    """Requested resource does not exist, or is restricted for this caller (ADR-002)."""


class ForbiddenError(AppError):
    """Caller is authenticated but not permitted to perform this action."""


class ConflictError(AppError):
    """Request conflicts with the current state of the resource (e.g. invalid transition)."""


class ValidationError(AppError):
    """Request failed a business-rule validation not expressible via schema alone."""
