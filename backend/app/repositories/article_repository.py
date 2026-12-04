"""Article data access: queries only, no business rules (design/architecture.md §2).

Role-based status visibility is intersected with any caller-supplied
status filter here, before the query runs, so callers can never widen
their own visibility via query parameters (FR-029, design/database-design.md §4).
"""

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, selectinload

from app.models.article import Article
from app.models.enums import ArticleStatus
from app.models.tag import Tag

SORTABLE_FIELDS = {"created_at", "updated_at", "title"}


def get_or_create_tags(db: Session, names: list[str]) -> list[Tag]:
    tags: list[Tag] = []
    for name in names:
        tag = db.query(Tag).filter(Tag.name == name).first()
        if tag is None:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


def create(
    db: Session,
    *,
    title: str,
    content: str,
    category_id: int,
    tags: list[Tag],
    created_by: int,
) -> Article:
    article = Article(
        title=title,
        content=content,
        category_id=category_id,
        tags=tags,
        created_by=created_by,
        updated_by=created_by,
    )
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


def save(db: Session, article: Article) -> Article:
    db.commit()
    db.refresh(article)
    return article


def get_by_id(
    db: Session, article_id: int, allowed_statuses: frozenset[ArticleStatus]
) -> Article | None:
    return (
        db.query(Article)
        .options(selectinload(Article.category), selectinload(Article.tags))
        .filter(
            Article.id == article_id,
            Article.is_deleted.is_(False),
            Article.status.in_(allowed_statuses),
        )
        .first()
    )


def list_articles(
    db: Session,
    *,
    allowed_statuses: frozenset[ArticleStatus],
    status_filter: ArticleStatus | None = None,
    category_id: int | None = None,
    tag: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
    sort_by: str = "updated_at",
    sort_order: str = "desc",
) -> tuple[list[Article], int]:
    effective_statuses = (
        {status_filter} & allowed_statuses if status_filter is not None else allowed_statuses
    )

    query = (
        db.query(Article)
        .options(selectinload(Article.category), selectinload(Article.tags))
        .filter(Article.is_deleted.is_(False), Article.status.in_(effective_statuses))
    )

    if category_id is not None:
        query = query.filter(Article.category_id == category_id)

    if tag is not None:
        query = query.filter(Article.tags.any(func.lower(Tag.name) == tag.lower()))

    if search is not None:
        needle = f"%{search.lower()}%"
        query = query.filter(
            or_(
                func.lower(Article.title).like(needle),
                func.lower(Article.content).like(needle),
            )
        )

    total = query.count()

    sort_column = getattr(Article, sort_by)
    sort_column = sort_column.desc() if sort_order == "desc" else sort_column.asc()
    query = query.order_by(sort_column)

    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total
