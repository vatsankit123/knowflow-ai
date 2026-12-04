"""Import every model module so `Base.metadata.create_all()` sees all tables."""

from app.models.article import Article
from app.models.article_version import ArticleVersion
from app.models.category import Category
from app.models.enums import ArticleStatus, UserRole
from app.models.tag import Tag, article_tags
from app.models.user import User

__all__ = [
    "Article",
    "ArticleVersion",
    "ArticleStatus",
    "Category",
    "Tag",
    "User",
    "UserRole",
    "article_tags",
]
