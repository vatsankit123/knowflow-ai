"""Schema, relationship, constraint, and seed tests for TASK-002."""

import pytest
from sqlalchemy.exc import IntegrityError

from app.database.seed import DEMO_ARTICLES, DEMO_CATEGORIES, DEMO_USERS, seed
from app.models.article import Article
from app.models.article_version import ArticleVersion
from app.models.category import Category
from app.models.enums import ArticleStatus, UserRole
from app.models.tag import Tag, article_tags
from app.models.user import User


def _make_user(db, email: str = "user@example.com", role: UserRole = UserRole.VIEWER) -> User:
    user = User(name="Test User", email=email, password_hash="hash", role=role)
    db.add(user)
    db.flush()
    return user


def _make_category(db, name: str = "Category") -> Category:
    category = Category(name=name)
    db.add(category)
    db.flush()
    return category


def test_unique_email_rejected(db_session):  # FR-001
    _make_user(db_session, email="dup@example.com")
    db_session.commit()
    with pytest.raises(IntegrityError):
        _make_user(db_session, email="dup@example.com")
        db_session.commit()


def test_unique_category_name_rejected(db_session):  # FR-009
    _make_category(db_session, name="Dup Category")
    db_session.commit()
    with pytest.raises(IntegrityError):
        _make_category(db_session, name="Dup Category")
        db_session.commit()


def test_article_tags_composite_key_prevents_duplicates(
    db_session,
):  # design/database-design.md §2.5
    user = _make_user(db_session)
    category = _make_category(db_session)
    tag = Tag(name="setup")
    db_session.add(tag)
    db_session.flush()
    article = Article(
        title="Composite Key Test",
        content="content",
        status=ArticleStatus.DRAFT,
        category_id=category.id,
        created_by=user.id,
        updated_by=user.id,
    )
    db_session.add(article)
    db_session.flush()

    db_session.execute(article_tags.insert().values(article_id=article.id, tag_id=tag.id))
    db_session.commit()

    with pytest.raises(IntegrityError):
        db_session.execute(article_tags.insert().values(article_id=article.id, tag_id=tag.id))
        db_session.commit()


def test_article_version_unique_constraint(db_session):  # design/database-design.md §2.6
    user = _make_user(db_session)
    category = _make_category(db_session)
    article = Article(
        title="Versioned Article",
        content="content",
        status=ArticleStatus.DRAFT,
        category_id=category.id,
        created_by=user.id,
        updated_by=user.id,
    )
    db_session.add(article)
    db_session.flush()

    version_kwargs = {
        "article_id": article.id,
        "version_number": 1,
        "title_snapshot": "Versioned Article",
        "content_snapshot": "content",
        "status_snapshot": ArticleStatus.DRAFT,
        "changed_by": user.id,
    }
    db_session.add(ArticleVersion(**version_kwargs))
    db_session.commit()

    db_session.add(ArticleVersion(**version_kwargs))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_article_relationships_resolve_without_ambiguous_join(db_session):  # TASK-002 §15 risk
    creator = _make_user(db_session, email="creator@example.com", role=UserRole.EDITOR)
    publisher = _make_user(db_session, email="publisher@example.com", role=UserRole.ADMIN)
    archiver = _make_user(db_session, email="archiver@example.com", role=UserRole.ADMIN)
    category = _make_category(db_session)

    article = Article(
        title="Relationship Test",
        content="content",
        status=ArticleStatus.ARCHIVED,
        category_id=category.id,
        created_by=creator.id,
        updated_by=creator.id,
        published_by=publisher.id,
        archived_by=archiver.id,
    )
    db_session.add(article)
    db_session.commit()
    db_session.refresh(article)

    assert article.creator.id == creator.id
    assert article.updater.id == creator.id
    assert article.publisher.id == publisher.id
    assert article.archiver.id == archiver.id


def test_seed_is_idempotent(db_session):  # TASK-002 step 10/11
    seed(session=db_session)
    user_count_first = db_session.query(User).count()
    category_count_first = db_session.query(Category).count()
    article_count_first = db_session.query(Article).count()

    seed(session=db_session)
    user_count_second = db_session.query(User).count()
    category_count_second = db_session.query(Category).count()
    article_count_second = db_session.query(Article).count()

    assert user_count_first == len(DEMO_USERS) == user_count_second
    assert category_count_first == len(DEMO_CATEGORIES) == category_count_second
    assert article_count_first == len(DEMO_ARTICLES) == article_count_second
