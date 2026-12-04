"""Version-history endpoints (design/api-design.md §5, FR-033..FR-036).

ADMIN/EDITOR only (FR-035: VIEWER is forbidden, not just restricted by
content visibility).
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser, require_role
from app.database.session import get_db
from app.models.enums import UserRole
from app.schemas.version import ArticleVersionResponse
from app.services import version_service

router = APIRouter(prefix="/articles/{article_id}/versions", tags=["versions"])

VersionViewer = Annotated[object, Depends(require_role(UserRole.ADMIN, UserRole.EDITOR))]


@router.get("", response_model=list[ArticleVersionResponse])
def list_versions(
    article_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _viewer: VersionViewer,
) -> list[ArticleVersionResponse]:
    versions = version_service.list_versions(db, article_id, current_user)
    return [ArticleVersionResponse.model_validate(v) for v in versions]


@router.get("/{version_number}", response_model=ArticleVersionResponse)
def get_version(
    article_id: int,
    version_number: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUser,
    _viewer: VersionViewer,
) -> ArticleVersionResponse:
    version = version_service.get_version(db, article_id, version_number, current_user)
    return ArticleVersionResponse.model_validate(version)
