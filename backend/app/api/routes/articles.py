"""Article endpoints (design/api-design.md §4, FR-015..FR-037, ADR-002).

Scope note: edit/publish/archive apply direct mutations only in TASK-005;
TASK-006 adds the version-snapshot transaction (see
services/article_service.py module docstring).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser, require_role
from app.database.session import get_db
from app.models.enums import ArticleStatus, UserRole
from app.schemas.article import (
    ArticleCreate,
    ArticleDeleteResponse,
    ArticleDetail,
    ArticleListItem,
    ArticleListResponse,
    ArticleUpdate,
)
from app.services import article_service

router = APIRouter(prefix="/articles", tags=["articles"])

ContentCreator = Annotated[object, Depends(require_role(UserRole.ADMIN, UserRole.EDITOR))]
AdminUser = Annotated[object, Depends(require_role(UserRole.ADMIN))]


@router.post("", response_model=ArticleDetail, status_code=201)
def create_article(
    payload: ArticleCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _creator: ContentCreator,
) -> ArticleDetail:
    article = article_service.create_article(
        db,
        current_user=current_user,
        title=payload.title,
        content=payload.content,
        category_id=payload.category_id,
        tags=payload.tags,
    )
    return ArticleDetail.from_model(article)


@router.get("", response_model=ArticleListResponse)
def list_articles(
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    search: str | None = None,
    category_id: int | None = None,
    tag: str | None = None,
    status: ArticleStatus | None = None,
    sort_by: str = "updated_at",
    sort_order: str = "desc",
) -> ArticleListResponse:
    items, total = article_service.list_articles(
        db,
        current_user=current_user,
        status_filter=status,
        category_id=category_id,
        tag=tag,
        search=search,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return ArticleListResponse(
        items=[ArticleListItem.from_model(article) for article in items],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/{article_id}", response_model=ArticleDetail)
def get_article(
    article_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
) -> ArticleDetail:
    article = article_service.get_article(db, article_id, current_user)
    return ArticleDetail.from_model(article)


@router.patch("/{article_id}", response_model=ArticleDetail)
def update_article(
    article_id: int,
    payload: ArticleUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _creator: ContentCreator,
) -> ArticleDetail:
    updates = payload.model_dump(exclude_unset=True, exclude={"change_summary"})
    article = article_service.update_article(
        db, article_id, current_user, updates, payload.change_summary
    )
    return ArticleDetail.from_model(article)


@router.post("/{article_id}/publish", response_model=ArticleDetail)
def publish_article(
    article_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _creator: ContentCreator,
) -> ArticleDetail:
    article = article_service.publish_article(db, article_id, current_user)
    return ArticleDetail.from_model(article)


@router.post("/{article_id}/archive", response_model=ArticleDetail)
def archive_article(
    article_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _admin: AdminUser,
) -> ArticleDetail:
    article = article_service.archive_article(db, article_id, current_user)
    return ArticleDetail.from_model(article)


@router.delete("/{article_id}", response_model=ArticleDeleteResponse)
def delete_article(
    article_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _admin: AdminUser,
) -> ArticleDeleteResponse:
    article = article_service.soft_delete_article(db, article_id, current_user)
    return ArticleDeleteResponse(id=article.id, is_deleted=True)
