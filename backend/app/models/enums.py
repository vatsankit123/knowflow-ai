"""Shared enums for user roles and article lifecycle status (FR-001, FR-015)."""

import enum


class UserRole(str, enum.Enum):  # noqa: UP042 - str mixin needed for DB/JSON serialization
    ADMIN = "ADMIN"
    EDITOR = "EDITOR"
    VIEWER = "VIEWER"


class ArticleStatus(str, enum.Enum):  # noqa: UP042 - str mixin needed for DB/JSON serialization
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"
