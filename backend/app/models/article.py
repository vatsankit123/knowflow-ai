"""Article model (design/database-design.md §2.3, FR-015..FR-037).

Four distinct foreign keys to `users` (created_by, updated_by, published_by,
archived_by) require explicit `foreign_keys=` on every relationship to
avoid ambiguous-join errors (see TASK-002 risk table).
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import ArticleStatus
from app.models.tag import article_tags

if TYPE_CHECKING:
    from app.models.article_version import ArticleVersion
    from app.models.category import Category
    from app.models.tag import Tag
    from app.models.user import User


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ArticleStatus] = mapped_column(
        Enum(ArticleStatus), nullable=False, default=ArticleStatus.DRAFT, index=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"), nullable=False, index=True
    )
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    updated_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    published_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    archived_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now(), index=True
    )

    category: Mapped["Category"] = relationship("Category", back_populates="articles")
    creator: Mapped["User"] = relationship(
        "User", foreign_keys=[created_by], back_populates="created_articles"
    )
    updater: Mapped["User"] = relationship(
        "User", foreign_keys=[updated_by], back_populates="updated_articles"
    )
    publisher: Mapped["User | None"] = relationship(
        "User", foreign_keys=[published_by], back_populates="published_articles"
    )
    archiver: Mapped["User | None"] = relationship(
        "User", foreign_keys=[archived_by], back_populates="archived_articles"
    )
    tags: Mapped[list["Tag"]] = relationship(
        "Tag", secondary=article_tags, back_populates="articles"
    )
    versions: Mapped[list["ArticleVersion"]] = relationship(
        "ArticleVersion", back_populates="article"
    )
