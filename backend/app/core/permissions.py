"""Central role -> allowed-action reference (design/security-design.md §2.1).

Used by `api/dependencies.require_role` and, in later tasks, by services
that need the same permission matrix without duplicating it.
"""

from app.models.enums import ArticleStatus, UserRole

# Role sets for actions introduced so far. Later tasks (categories,
# articles, version history) will extend this dict without changing the
# shape, per design/architecture.md's "one place" guidance.
ADMIN_ONLY: frozenset[UserRole] = frozenset({UserRole.ADMIN})
ADMIN_AND_EDITOR: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.EDITOR})
ANY_ROLE: frozenset[UserRole] = frozenset({UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER})

# Role -> visible article statuses (design/database-design.md §4, FR-025).
ARTICLE_VISIBLE_STATUSES: dict[UserRole, frozenset[ArticleStatus]] = {
    UserRole.VIEWER: frozenset({ArticleStatus.PUBLISHED}),
    UserRole.EDITOR: frozenset({ArticleStatus.DRAFT, ArticleStatus.PUBLISHED}),
    UserRole.ADMIN: frozenset(
        {ArticleStatus.DRAFT, ArticleStatus.PUBLISHED, ArticleStatus.ARCHIVED}
    ),
}
