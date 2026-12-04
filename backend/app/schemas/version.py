"""ArticleVersion response schema (design/api-design.md §5, FR-033..FR-036)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import ArticleStatus


class ArticleVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    article_id: int
    version_number: int
    title_snapshot: str
    content_snapshot: str
    status_snapshot: ArticleStatus
    category_id_snapshot: int | None
    tags_snapshot: list[str] | None
    changed_by: int
    change_summary: str | None
    created_at: datetime
