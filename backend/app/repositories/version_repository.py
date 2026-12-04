"""Version snapshot data access (design/database-design.md §2.6, §3).

No commit here — `services/version_service.snapshot_and_apply()` owns the
single transaction boundary covering snapshot + mutation (FR-018, NFR-003).
"""

from sqlalchemy.orm import Session

from app.models.article import Article
from app.models.article_version import ArticleVersion


def create_snapshot(
    db: Session, article: Article, *, changed_by: int, change_summary: str | None
) -> ArticleVersion:
    """Capture the article's *current* (pre-mutation) state at its current version_number."""
    snapshot = ArticleVersion(
        article_id=article.id,
        version_number=article.version_number,
        title_snapshot=article.title,
        content_snapshot=article.content,
        status_snapshot=article.status,
        category_id_snapshot=article.category_id,
        tags_snapshot=[tag.name for tag in article.tags],
        changed_by=changed_by,
        change_summary=change_summary,
    )
    db.add(snapshot)
    db.flush()
    return snapshot


def list_versions(db: Session, article_id: int) -> list[ArticleVersion]:
    return (
        db.query(ArticleVersion)
        .filter(ArticleVersion.article_id == article_id)
        .order_by(ArticleVersion.version_number.desc())
        .all()
    )


def get_version(db: Session, article_id: int, version_number: int) -> ArticleVersion | None:
    return (
        db.query(ArticleVersion)
        .filter(
            ArticleVersion.article_id == article_id,
            ArticleVersion.version_number == version_number,
        )
        .first()
    )
