"""Version-history business logic (design/database-design.md §3, FR-018, FR-033..FR-036, NFR-003).

`snapshot_and_apply()` is the single-transaction primitive `article_service`
wraps `update_article`/`publish_article`/`archive_article` with: snapshot
the pre-change state, apply the mutation, increment version_number, commit
atomically. Any failure (including inside the mutator) rolls back both the
snapshot insert and the mutation together.

`list_versions`/`get_version` re-implement the small "fetch a visible
article or 404" check directly (rather than importing `article_service`)
to avoid a circular import, since `article_service` imports this module.
"""

from collections.abc import Callable

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.permissions import ARTICLE_VISIBLE_STATUSES
from app.models.article import Article
from app.models.article_version import ArticleVersion
from app.models.user import User
from app.repositories import article_repository, version_repository


def snapshot_and_apply(
    db: Session,
    article: Article,
    mutator: Callable[[Article], None],
    actor: User,
    change_summary: str | None,
) -> Article:
    try:
        version_repository.create_snapshot(
            db, article, changed_by=actor.id, change_summary=change_summary
        )
        mutator(article)
        article.version_number += 1
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(article)
    return article


def _get_visible_article_or_404(db: Session, article_id: int, current_user: User) -> Article:
    allowed = ARTICLE_VISIBLE_STATUSES[current_user.role]
    article = article_repository.get_by_id(db, article_id, allowed)
    if article is None:
        raise NotFoundError("Article not found.")
    return article


def list_versions(db: Session, article_id: int, current_user: User) -> list[ArticleVersion]:
    _get_visible_article_or_404(db, article_id, current_user)
    return version_repository.list_versions(db, article_id)


def get_version(
    db: Session, article_id: int, version_number: int, current_user: User
) -> ArticleVersion:
    _get_visible_article_or_404(db, article_id, current_user)
    version = version_repository.get_version(db, article_id, version_number)
    if version is None:
        raise NotFoundError("Version not found.")
    return version
