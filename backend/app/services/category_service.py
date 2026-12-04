"""Category business logic (design/security-design.md §2.1: manage categories = ADMIN only).

FR-009..FR-014. Duplicate-name checks are case-insensitive and enforced
here (not relied upon as a DB-level constraint, since SQLite's default
TEXT comparison is case-sensitive).
"""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.category import Category
from app.repositories import category_repository


def list_active_categories(db: Session) -> list[Category]:
    return category_repository.list_active(db)


def get_active_category(db: Session, category_id: int) -> Category:
    category = category_repository.get_active_by_id(db, category_id)
    if category is None:
        raise NotFoundError("Category not found.")
    return category


def assert_category_assignable(db: Session, category_id: int) -> Category:
    """Raise if `category_id` does not reference an active category (FR-013).

    Reused by later tasks (e.g. article create/update) to block assignment
    of a missing or deactivated category.
    """
    category = category_repository.get_active_by_id(db, category_id)
    if category is None:
        raise ConflictError("Category is inactive or does not exist.")
    return category


def create_category(db: Session, *, name: str, description: str | None) -> Category:
    if category_repository.get_by_name_case_insensitive(db, name) is not None:
        raise ConflictError("A category with this name already exists.")
    return category_repository.create(db, name=name, description=description)


def update_category(db: Session, category_id: int, updates: dict) -> Category:
    """Apply only the fields present in `updates` (caller passes exclude_unset dict)."""
    category = category_repository.get_active_by_id(db, category_id)
    if category is None:
        raise NotFoundError("Category not found.")

    new_name = updates.get("name")
    if new_name is not None and new_name.lower() != category.name.lower():
        existing = category_repository.get_by_name_case_insensitive(db, new_name)
        if existing is not None and existing.id != category.id:
            raise ConflictError("A category with this name already exists.")

    if "name" in updates:
        category.name = updates["name"]
    if "description" in updates:
        category.description = updates["description"]
    if "is_active" in updates:
        category.is_active = updates["is_active"]

    return category_repository.save(db, category)


def deactivate_category(db: Session, category_id: int) -> Category:
    category = category_repository.get_active_by_id(db, category_id)
    if category is None:
        raise NotFoundError("Category not found.")

    category.is_active = False
    return category_repository.save(db, category)
