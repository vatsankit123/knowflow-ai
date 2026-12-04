"""Article request/response schemas (design/api-design.md §4, FR-015..FR-037).

Version-snapshot/version_number increments are deferred to TASK-006;
`change_summary` is accepted here but currently unused (documented, not a
silent placeholder).
"""

from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.enums import ArticleStatus

if TYPE_CHECKING:
    from app.models.article import Article


class ArticleCreate(BaseModel):
    title: str
    content: str
    category_id: int
    tags: list[str] = []

    @field_validator("title", "content")
    @classmethod
    def _must_not_be_empty(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("must not be empty")
        return trimmed


class ArticleUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    category_id: int | None = None
    tags: list[str] | None = None
    change_summary: str | None = None

    @field_validator("title", "content")
    @classmethod
    def _must_not_be_empty(cls, value: str | None) -> str | None:
        if value is None:
            return value
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("must not be empty")
        return trimmed


class CategoryBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class AuthorBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ArticleListItem(BaseModel):
    id: int
    title: str
    content_preview: str
    category: CategoryBrief
    tags: list[str]
    status: ArticleStatus
    author: AuthorBrief
    updated_at: datetime

    @classmethod
    def from_model(cls, article: "Article") -> "ArticleListItem":
        content = article.content
        preview = content if len(content) <= 200 else content[:197] + "..."
        return cls(
            id=article.id,
            title=article.title,
            content_preview=preview,
            category=CategoryBrief.model_validate(article.category),
            tags=sorted(tag.name for tag in article.tags),
            status=article.status,
            author=AuthorBrief.model_validate(article.creator),
            updated_at=article.updated_at,
        )


class ArticleListResponse(BaseModel):
    items: list[ArticleListItem]
    page: int
    page_size: int
    total: int


class ArticleDeleteResponse(BaseModel):
    id: int
    is_deleted: bool = True


class ArticleDetail(BaseModel):
    id: int
    title: str
    content: str
    status: ArticleStatus
    category: CategoryBrief
    tags: list[str]
    author: AuthorBrief
    version_number: int
    created_at: datetime
    updated_at: datetime
    published_at: datetime | None
    archived_at: datetime | None

    @classmethod
    def from_model(cls, article: "Article") -> "ArticleDetail":
        return cls(
            id=article.id,
            title=article.title,
            content=article.content,
            status=article.status,
            category=CategoryBrief.model_validate(article.category),
            tags=sorted(tag.name for tag in article.tags),
            author=AuthorBrief.model_validate(article.creator),
            version_number=article.version_number,
            created_at=article.created_at,
            updated_at=article.updated_at,
            published_at=article.published_at,
            archived_at=article.archived_at,
        )
