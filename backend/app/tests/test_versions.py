"""Version-history tests (TASK-006): snapshot-on-edit, rollback, list/get, RBAC.

FR-018, FR-033..FR-036, NFR-003, AC-010, AC-022, AC-023, AC-024.
"""

from fastapi.testclient import TestClient

from app.core.security import create_access_token, hash_password
from app.models.article import Article
from app.models.article_version import ArticleVersion
from app.models.category import Category
from app.models.enums import ArticleStatus, UserRole
from app.models.user import User


def _create_user(client: TestClient, email: str, role: UserRole) -> User:
    db = client.session_factory()
    try:
        user = User(
            name=f"{role.value} User",
            email=email,
            password_hash=hash_password("Password123!"),
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


def _auth_headers(user: User) -> dict:
    token = create_access_token(user_id=user.id, role=user.role.value)
    return {"Authorization": f"Bearer {token}"}


def _create_category(client: TestClient, name: str, is_active: bool = True) -> Category:
    db = client.session_factory()
    try:
        category = Category(name=name, is_active=is_active)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    finally:
        db.close()


def _create_article(
    client: TestClient,
    *,
    title: str,
    content: str,
    category_id: int,
    creator_id: int,
    status: ArticleStatus = ArticleStatus.DRAFT,
) -> Article:
    db = client.session_factory()
    try:
        article = Article(
            title=title,
            content=content,
            category_id=category_id,
            status=status,
            created_by=creator_id,
            updated_by=creator_id,
        )
        db.add(article)
        db.commit()
        db.refresh(article)
        return article
    finally:
        db.close()


def test_edit_creates_version_snapshot_ac022(client: TestClient) -> None:  # TEST-016
    category = _create_category(client, "Snapshot")
    admin = _create_user(client, "admin-snapshot@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="Original Title",
        content="Original content.",
        category_id=category.id,
        creator_id=admin.id,
    )

    response = client.patch(
        f"/api/v1/articles/{article.id}",
        json={"title": "New Title", "change_summary": "Renamed"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["version_number"] == 2

    db = client.session_factory()
    try:
        versions = db.query(ArticleVersion).filter(ArticleVersion.article_id == article.id).all()
        assert len(versions) == 1
        snapshot = versions[0]
        assert snapshot.version_number == 1
        assert snapshot.title_snapshot == "Original Title"
        assert snapshot.content_snapshot == "Original content."
        assert snapshot.changed_by == admin.id
        assert snapshot.change_summary == "Renamed"

        row = db.query(Article).filter(Article.id == article.id).first()
        assert row.version_number == 2
        assert row.title == "New Title"
    finally:
        db.close()


def test_failed_update_leaves_no_partial_version_ac023(client: TestClient) -> None:  # TEST-017
    category = _create_category(client, "Rollback")
    admin = _create_user(client, "admin-rollback@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="Stable Title",
        content="Stable content.",
        category_id=category.id,
        creator_id=admin.id,
    )

    response = client.patch(
        f"/api/v1/articles/{article.id}",
        json={"title": "Should Not Stick", "category_id": 999999},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 409

    db = client.session_factory()
    try:
        versions = db.query(ArticleVersion).filter(ArticleVersion.article_id == article.id).all()
        assert versions == []

        row = db.query(Article).filter(Article.id == article.id).first()
        assert row.version_number == 1
        assert row.title == "Stable Title"
    finally:
        db.close()


def test_list_versions_descending_ac024(client: TestClient) -> None:  # TEST-031
    category = _create_category(client, "List Versions")
    admin = _create_user(client, "admin-list-versions@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="V1",
        content="content v1",
        category_id=category.id,
        creator_id=admin.id,
    )
    client.patch(
        f"/api/v1/articles/{article.id}", json={"title": "V2"}, headers=_auth_headers(admin)
    )
    client.patch(
        f"/api/v1/articles/{article.id}", json={"title": "V3"}, headers=_auth_headers(admin)
    )

    response = client.get(f"/api/v1/articles/{article.id}/versions", headers=_auth_headers(admin))

    assert response.status_code == 200
    version_numbers = [v["version_number"] for v in response.json()]
    assert version_numbers == [2, 1]


def test_get_specific_version_ac024(client: TestClient) -> None:  # TEST-032
    category = _create_category(client, "Get Version")
    admin = _create_user(client, "admin-get-version@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="Initial Title",
        content="Initial content.",
        category_id=category.id,
        creator_id=admin.id,
    )
    client.patch(
        f"/api/v1/articles/{article.id}", json={"title": "Changed"}, headers=_auth_headers(admin)
    )

    response = client.get(f"/api/v1/articles/{article.id}/versions/1", headers=_auth_headers(admin))

    assert response.status_code == 200
    body = response.json()
    assert body["version_number"] == 1
    assert body["title_snapshot"] == "Initial Title"
    assert body["content_snapshot"] == "Initial content."


def test_viewer_forbidden_from_versions_ac010(client: TestClient) -> None:  # TEST-033
    category = _create_category(client, "Viewer Forbidden")
    admin = _create_user(client, "admin-viewer-forbidden@example.com", UserRole.ADMIN)
    viewer = _create_user(client, "viewer-forbidden@example.com", UserRole.VIEWER)
    article = _create_article(
        client,
        title="T",
        content="C",
        category_id=category.id,
        creator_id=admin.id,
    )

    list_response = client.get(
        f"/api/v1/articles/{article.id}/versions", headers=_auth_headers(viewer)
    )
    get_response = client.get(
        f"/api/v1/articles/{article.id}/versions/1", headers=_auth_headers(viewer)
    )

    assert list_response.status_code == 403
    assert get_response.status_code == 403


def test_publish_creates_version_snapshot(client: TestClient) -> None:
    category = _create_category(client, "Publish Snapshot")
    editor = _create_user(client, "editor-publish-snapshot@example.com", UserRole.EDITOR)
    article = _create_article(
        client,
        title="To Publish",
        content="content",
        category_id=category.id,
        creator_id=editor.id,
    )

    response = client.post(f"/api/v1/articles/{article.id}/publish", headers=_auth_headers(editor))

    assert response.status_code == 200
    assert response.json()["version_number"] == 2

    db = client.session_factory()
    try:
        snapshot = db.query(ArticleVersion).filter(ArticleVersion.article_id == article.id).first()
        assert snapshot.status_snapshot == ArticleStatus.DRAFT
    finally:
        db.close()


def test_archive_creates_version_snapshot(client: TestClient) -> None:
    category = _create_category(client, "Archive Snapshot")
    admin = _create_user(client, "admin-archive-snapshot@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="To Archive",
        content="content",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(f"/api/v1/articles/{article.id}/archive", headers=_auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["version_number"] == 2

    db = client.session_factory()
    try:
        snapshot = db.query(ArticleVersion).filter(ArticleVersion.article_id == article.id).first()
        assert snapshot.status_snapshot == ArticleStatus.PUBLISHED
    finally:
        db.close()
