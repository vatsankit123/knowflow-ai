"""Category endpoints (design/api-design.md §3, FR-009..FR-014).

List/get = any authenticated user; create/update/deactivate = ADMIN only
(design/security-design.md §2.1).
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser, require_role
from app.database.session import get_db
from app.models.enums import UserRole
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])

AdminUser = Annotated[object, Depends(require_role(UserRole.ADMIN))]


@router.get("", response_model=list[CategoryResponse])
def list_categories(
    db: Annotated[Session, Depends(get_db)],
    _current_user: CurrentUser,
) -> list[CategoryResponse]:
    categories = category_service.list_active_categories(db)
    return [CategoryResponse.model_validate(c) for c in categories]


@router.post("", response_model=CategoryResponse, status_code=201)
def create_category(
    payload: CategoryCreate,
    db: Annotated[Session, Depends(get_db)],
    _admin: AdminUser,
) -> CategoryResponse:
    category = category_service.create_category(
        db, name=payload.name, description=payload.description
    )
    return CategoryResponse.model_validate(category)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
    _current_user: CurrentUser,
) -> CategoryResponse:
    category = category_service.get_active_category(db, category_id)
    return CategoryResponse.model_validate(category)


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    db: Annotated[Session, Depends(get_db)],
    _admin: AdminUser,
) -> CategoryResponse:
    updates = payload.model_dump(exclude_unset=True)
    category = category_service.update_category(db, category_id, updates)
    return CategoryResponse.model_validate(category)


@router.delete("/{category_id}", response_model=CategoryResponse)
def deactivate_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
    _admin: AdminUser,
) -> CategoryResponse:
    category = category_service.deactivate_category(db, category_id)
    return CategoryResponse.model_validate(category)
