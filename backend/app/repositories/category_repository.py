"""Category data access: queries only, no business rules (design/architecture.md §2)."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.category import Category


def list_active(db: Session) -> list[Category]:
    return db.query(Category).filter(Category.is_active.is_(True)).order_by(Category.name).all()


def get_by_id(db: Session, category_id: int) -> Category | None:
    return db.query(Category).filter(Category.id == category_id).first()


def get_active_by_id(db: Session, category_id: int) -> Category | None:
    return (
        db.query(Category).filter(Category.id == category_id, Category.is_active.is_(True)).first()
    )


def get_by_name_case_insensitive(db: Session, name: str) -> Category | None:
    return db.query(Category).filter(func.lower(Category.name) == name.lower()).first()


def create(db: Session, *, name: str, description: str | None) -> Category:
    category = Category(name=name, description=description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def save(db: Session, category: Category) -> Category:
    db.commit()
    db.refresh(category)
    return category
