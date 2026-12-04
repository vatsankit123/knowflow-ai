"""ArticleVersion model (design/database-design.md §2.6, FR-018, FR-033..FR-036, NFR-003)."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    JSON,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import ArticleStatus

if TYPE_CHECKING:
    from app.models.article import Article
    from app.models.user import User


class ArticleVersion(Base):
    __tablename__ = "article_versions"
    __table_args__ = (UniqueConstraint("article_id", "version_number"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("articles.id"), nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title_snapshot: Mapped[str] = mapped_column(String(250), nullable=False)
    content_snapshot: Mapped[str] = mapped_column(Text, nullable=False)
    status_snapshot: Mapped[ArticleStatus] = mapped_column(Enum(ArticleStatus), nullable=False)
    # No FK: historical reference only, must survive category deletion/rename.
    category_id_snapshot: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tags_snapshot: Mapped[list | None] = mapped_column(JSON, nullable=True)
    changed_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    change_summary: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    article: Mapped["Article"] = relationship("Article", back_populates="versions")
    changed_by_user: Mapped["User"] = relationship(
        "User", foreign_keys=[changed_by], back_populates="article_versions"
    )
