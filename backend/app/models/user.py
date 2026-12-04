"""User model (design/database-design.md §2.1, FR-001..FR-008)."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import UserRole

if TYPE_CHECKING:
    from app.models.article import Article
    from app.models.article_version import ArticleVersion


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    created_articles: Mapped[list["Article"]] = relationship(
        "Article", foreign_keys="Article.created_by", back_populates="creator"
    )
    updated_articles: Mapped[list["Article"]] = relationship(
        "Article", foreign_keys="Article.updated_by", back_populates="updater"
    )
    published_articles: Mapped[list["Article"]] = relationship(
        "Article", foreign_keys="Article.published_by", back_populates="publisher"
    )
    archived_articles: Mapped[list["Article"]] = relationship(
        "Article", foreign_keys="Article.archived_by", back_populates="archiver"
    )
    article_versions: Mapped[list["ArticleVersion"]] = relationship(
        "ArticleVersion", foreign_keys="ArticleVersion.changed_by", back_populates="changed_by_user"
    )
