"""Article business logic: lifecycle transitions, visibility, and search/filter
orchestration (design/security-design.md §2.1, FR-015..FR-032, FR-037).

edit/publish/archive are wrapped in `version_service.snapshot_and_apply()`
(TASK-006): a pre-change snapshot is written, the mutation applied, and
`version_number` incremented, all in one transaction (FR-018, NFR-003).
"""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.permissions import ARTICLE_VISIBLE_STATUSES
from app.core.tags import normalize_tag_names
from app.models.article import Article
from app.models.enums import ArticleStatus, UserRole
from app.models.user import User
from app.repositories import article_repository
from app.services import version_service
from app.services.category_service import assert_category_assignable
from app.services.retrieval_service import retrieval_service

SORT_ORDERS = {"asc", "desc"}
_ARTICLE_NOT_FOUND = "Article not found."


def allowed_statuses_for(role: UserRole) -> frozenset[ArticleStatus]:
    return ARTICLE_VISIBLE_STATUSES[role]


def _get_visible_article(db: Session, article_id: int, current_user: User) -> Article:
    allowed = allowed_statuses_for(current_user.role)
    article = article_repository.get_by_id(db, article_id, allowed)
    if article is None:
        raise NotFoundError(_ARTICLE_NOT_FOUND)
    return article


def _validate_sort(sort_by: str, sort_order: str) -> None:
    if sort_by not in article_repository.SORTABLE_FIELDS:
        raise ValidationError(
            f"Invalid sort_by field. Allowed: {sorted(article_repository.SORTABLE_FIELDS)}."
        )
    if sort_order not in SORT_ORDERS:
        raise ValidationError("Invalid sort_order. Allowed: 'asc', 'desc'.")


def create_article(
    db: Session,
    *,
    current_user: User,
    title: str,
    content: str,
    category_id: int,
    tags: list[str],
) -> Article:
    assert_category_assignable(db, category_id)
    normalized_tags = normalize_tag_names(tags)
    tag_rows = article_repository.get_or_create_tags(db, normalized_tags)
    return article_repository.create(
        db,
        title=title,
        content=content,
        category_id=category_id,
        tags=tag_rows,
        created_by=current_user.id,
    )


def list_articles(
    db: Session,
    *,
    current_user: User,
    status_filter: ArticleStatus | None,
    category_id: int | None,
    tag: str | None,
    search: str | None,
    page: int,
    page_size: int,
    sort_by: str,
    sort_order: str,
) -> tuple[list[Article], int]:
    _validate_sort(sort_by, sort_order)
    allowed = allowed_statuses_for(current_user.role)
    return article_repository.list_articles(
        db,
        allowed_statuses=allowed,
        status_filter=status_filter,
        category_id=category_id,
        tag=tag,
        search=search,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )


def get_article(db: Session, article_id: int, current_user: User) -> Article:
    return _get_visible_article(db, article_id, current_user)


def update_article(
    db: Session,
    article_id: int,
    current_user: User,
    updates: dict,
    change_summary: str | None = None,
) -> Article:
    article = _get_visible_article(db, article_id, current_user)
    if article.status == ArticleStatus.ARCHIVED:
        raise ConflictError("Cannot edit an archived article.")

    def _apply(art: Article) -> None:
        if "category_id" in updates:
            assert_category_assignable(db, updates["category_id"])
            art.category_id = updates["category_id"]
        if "title" in updates:
            art.title = updates["title"]
        if "content" in updates:
            art.content = updates["content"]
        if "tags" in updates:
            normalized_tags = normalize_tag_names(updates["tags"])
            art.tags = article_repository.get_or_create_tags(db, normalized_tags)
        art.updated_by = current_user.id

    updated = version_service.snapshot_and_apply(db, article, _apply, current_user, change_summary)
    retrieval_service.refresh_index(db)
    return updated


def publish_article(db: Session, article_id: int, current_user: User) -> Article:
    article = _get_visible_article(db, article_id, current_user)
    if article.status != ArticleStatus.DRAFT:
        raise ConflictError("Only a DRAFT article can be published.")
    if not article.title.strip() or not article.content.strip():
        raise ValidationError("Article must have a non-empty title and content to publish.")

    assert_category_assignable(db, article.category_id)

    def _apply(art: Article) -> None:
        art.status = ArticleStatus.PUBLISHED
        art.published_by = current_user.id
        art.published_at = datetime.now(UTC)
        art.updated_by = current_user.id

    updated = version_service.snapshot_and_apply(db, article, _apply, current_user, None)
    retrieval_service.refresh_index(db)
    return updated


def archive_article(db: Session, article_id: int, current_user: User) -> Article:
    article = _get_visible_article(db, article_id, current_user)
    if article.status != ArticleStatus.PUBLISHED:
        raise ConflictError("Only a PUBLISHED article can be archived.")

    def _apply(art: Article) -> None:
        art.status = ArticleStatus.ARCHIVED
        art.archived_by = current_user.id
        art.archived_at = datetime.now(UTC)
        art.updated_by = current_user.id

    updated = version_service.snapshot_and_apply(db, article, _apply, current_user, None)
    retrieval_service.refresh_index(db)
    return updated


def soft_delete_article(db: Session, article_id: int, current_user: User) -> Article:
    article = _get_visible_article(db, article_id, current_user)

    article.is_deleted = True
    article.updated_by = current_user.id
    saved = article_repository.save(db, article)
    retrieval_service.refresh_index(db)
    return saved
