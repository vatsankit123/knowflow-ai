"""Article endpoint tests (TASK-005): create/list/get/update/publish/archive/delete.

FR-015..FR-032, FR-037, ADR-002 (restricted direct access -> 404).
"""

from fastapi.testclient import TestClient

from app.core.security import create_access_token, hash_password
from app.models.article import Article
from app.models.category import Category
from app.models.enums import ArticleStatus, UserRole
from app.models.tag import Tag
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
        category = Category(name=name, description="desc", is_active=is_active)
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
    tags: list[str] | None = None,
    is_deleted: bool = False,
) -> Article:
    db = client.session_factory()
    try:
        tag_rows = []
        for name in tags or []:
            tag = db.query(Tag).filter(Tag.name == name).first()
            if tag is None:
                tag = Tag(name=name)
                db.add(tag)
                db.flush()
            tag_rows.append(tag)

        article = Article(
            title=title,
            content=content,
            category_id=category_id,
            status=status,
            created_by=creator_id,
            updated_by=creator_id,
            is_deleted=is_deleted,
            tags=tag_rows,
        )
        db.add(article)
        db.commit()
        db.refresh(article)
        return article
    finally:
        db.close()


def _roles(client: TestClient, prefix: str) -> dict[str, User]:
    return {
        "ADMIN": _create_user(client, f"{prefix}-admin@example.com", UserRole.ADMIN),
        "EDITOR": _create_user(client, f"{prefix}-editor@example.com", UserRole.EDITOR),
        "VIEWER": _create_user(client, f"{prefix}-viewer@example.com", UserRole.VIEWER),
    }


# --- Creation -----------------------------------------------------------


def test_admin_and_editor_can_create_draft_article(client: TestClient) -> None:  # TEST-014
    category = _create_category(client, "Setup")
    for role_name in ("ADMIN", "EDITOR"):
        users = _roles(client, f"create-{role_name.lower()}")
        response = client.post(
            "/api/v1/articles",
            json={"title": "New Article", "content": "Some content.", "category_id": category.id},
            headers=_auth_headers(users[role_name]),
        )

        assert response.status_code == 201
        body = response.json()
        assert body["status"] == "DRAFT"


def test_viewer_cannot_create_article(client: TestClient) -> None:
    category = _create_category(client, "Setup-Viewer")
    viewer = _create_user(client, "viewer-create@example.com", UserRole.VIEWER)

    response = client.post(
        "/api/v1/articles",
        json={"title": "Blocked", "content": "Content.", "category_id": category.id},
        headers=_auth_headers(viewer),
    )

    assert response.status_code == 403


def test_create_rejects_inactive_category(client: TestClient) -> None:  # TEST-015
    category = _create_category(client, "Inactive Cat", is_active=False)
    editor = _create_user(client, "editor-inactive-cat@example.com", UserRole.EDITOR)

    response = client.post(
        "/api/v1/articles",
        json={"title": "Will Fail", "content": "Content.", "category_id": category.id},
        headers=_auth_headers(editor),
    )

    assert response.status_code == 409


def test_tags_are_normalized_and_deduplicated(client: TestClient) -> None:
    category = _create_category(client, "Tag Norm")
    editor = _create_user(client, "editor-tags@example.com", UserRole.EDITOR)

    response = client.post(
        "/api/v1/articles",
        json={
            "title": "Tagged",
            "content": "Content.",
            "category_id": category.id,
            "tags": ["  Setup  ", "setup", "Networking", ""],
        },
        headers=_auth_headers(editor),
    )

    assert response.status_code == 201
    assert sorted(response.json()["tags"]) == ["networking", "setup"]


# --- Visibility / listing -------------------------------------------------


def test_every_role_sees_only_permitted_statuses(client: TestClient) -> None:  # TEST-022
    category = _create_category(client, "Visibility")
    users = _roles(client, "visibility")
    admin_id = users["ADMIN"].id
    _create_article(
        client,
        title="Draft One",
        content="c",
        category_id=category.id,
        creator_id=admin_id,
        status=ArticleStatus.DRAFT,
    )
    _create_article(
        client,
        title="Published One",
        content="c",
        category_id=category.id,
        creator_id=admin_id,
        status=ArticleStatus.PUBLISHED,
    )
    _create_article(
        client,
        title="Archived One",
        content="c",
        category_id=category.id,
        creator_id=admin_id,
        status=ArticleStatus.ARCHIVED,
    )

    expected = {
        "VIEWER": {"Published One"},
        "EDITOR": {"Draft One", "Published One"},
        "ADMIN": {"Draft One", "Published One", "Archived One"},
    }
    for role_name, titles in expected.items():
        response = client.get("/api/v1/articles", headers=_auth_headers(users[role_name]))
        assert response.status_code == 200
        returned_titles = {item["title"] for item in response.json()["items"]}
        assert returned_titles == titles


def test_status_filter_cannot_bypass_role_visibility(client: TestClient) -> None:  # TEST-025
    category = _create_category(client, "Bypass Test")
    users = _roles(client, "bypass")
    _create_article(
        client,
        title="Hidden Draft",
        content="c",
        category_id=category.id,
        creator_id=users["ADMIN"].id,
        status=ArticleStatus.DRAFT,
    )

    response = client.get("/api/v1/articles?status=DRAFT", headers=_auth_headers(users["VIEWER"]))

    assert response.status_code == 200
    assert response.json()["items"] == []


def test_soft_deleted_articles_excluded_from_list(client: TestClient) -> None:  # TEST-034
    category = _create_category(client, "Deleted Exclusion")
    admin = _create_user(client, "admin-deleted-list@example.com", UserRole.ADMIN)
    _create_article(
        client,
        title="Deleted Article",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
        is_deleted=True,
    )

    response = client.get("/api/v1/articles", headers=_auth_headers(admin))

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()["items"]]
    assert "Deleted Article" not in titles


def test_search_works_against_title_and_content(client: TestClient) -> None:  # TEST-023
    category = _create_category(client, "Search")
    admin = _create_user(client, "admin-search@example.com", UserRole.ADMIN)
    _create_article(
        client,
        title="Unique Banana Title",
        content="unrelated",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )
    _create_article(
        client,
        title="Other",
        content="mentions banana in content",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )
    _create_article(
        client,
        title="Unrelated",
        content="nothing here",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.get("/api/v1/articles?search=banana", headers=_auth_headers(admin))

    assert response.status_code == 200
    titles = {item["title"] for item in response.json()["items"]}
    assert titles == {"Unique Banana Title", "Other"}


def test_category_filtering_works(client: TestClient) -> None:  # TEST-024
    category_a = _create_category(client, "Category A")
    category_b = _create_category(client, "Category B")
    admin = _create_user(client, "admin-cat-filter@example.com", UserRole.ADMIN)
    _create_article(
        client,
        title="In A",
        content="c",
        category_id=category_a.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )
    _create_article(
        client,
        title="In B",
        content="c",
        category_id=category_b.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.get(
        f"/api/v1/articles?category_id={category_a.id}", headers=_auth_headers(admin)
    )

    assert response.status_code == 200
    titles = {item["title"] for item in response.json()["items"]}
    assert titles == {"In A"}


def test_tag_filtering_works(client: TestClient) -> None:  # TEST-024
    category = _create_category(client, "Tag Filter")
    admin = _create_user(client, "admin-tag-filter@example.com", UserRole.ADMIN)
    _create_article(
        client,
        title="Tagged Networking",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
        tags=["networking"],
    )
    _create_article(
        client,
        title="Tagged Other",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
        tags=["other"],
    )

    response = client.get("/api/v1/articles?tag=networking", headers=_auth_headers(admin))

    assert response.status_code == 200
    titles = {item["title"] for item in response.json()["items"]}
    assert titles == {"Tagged Networking"}


def test_pagination_works(client: TestClient) -> None:  # TEST-026
    category = _create_category(client, "Pagination")
    admin = _create_user(client, "admin-pagination@example.com", UserRole.ADMIN)
    for i in range(5):
        _create_article(
            client,
            title=f"Page Article {i}",
            content="c",
            category_id=category.id,
            creator_id=admin.id,
            status=ArticleStatus.PUBLISHED,
        )

    response = client.get("/api/v1/articles?page=1&page_size=2", headers=_auth_headers(admin))

    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 2
    assert body["total"] == 5
    assert body["page"] == 1
    assert body["page_size"] == 2


def test_page_size_over_100_is_rejected(client: TestClient) -> None:  # TEST-026
    admin = _create_user(client, "admin-page-size@example.com", UserRole.ADMIN)

    response = client.get("/api/v1/articles?page_size=101", headers=_auth_headers(admin))

    assert response.status_code == 400


def test_safe_sort_fields_work(client: TestClient) -> None:
    category = _create_category(client, "Sort")
    admin = _create_user(client, "admin-sort@example.com", UserRole.ADMIN)
    _create_article(
        client,
        title="A Title",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )
    _create_article(
        client,
        title="Z Title",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.get(
        "/api/v1/articles?sort_by=title&sort_order=asc", headers=_auth_headers(admin)
    )

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()["items"]]
    assert titles == sorted(titles)


def test_invalid_sort_field_is_rejected(client: TestClient) -> None:
    admin = _create_user(client, "admin-bad-sort@example.com", UserRole.ADMIN)

    response = client.get("/api/v1/articles?sort_by=not_a_field", headers=_auth_headers(admin))

    assert response.status_code == 400


# --- Direct access / ADR-002 ----------------------------------------------


def test_viewer_404_on_direct_draft_access(client: TestClient) -> None:  # TEST-028
    category = _create_category(client, "Draft Access")
    users = _roles(client, "draft-access")
    article = _create_article(
        client,
        title="Draft",
        content="c",
        category_id=category.id,
        creator_id=users["ADMIN"].id,
        status=ArticleStatus.DRAFT,
    )

    response = client.get(f"/api/v1/articles/{article.id}", headers=_auth_headers(users["VIEWER"]))

    assert response.status_code == 404


def test_viewer_and_editor_404_on_archived_admin_200(client: TestClient) -> None:  # TEST-029
    category = _create_category(client, "Archived Access")
    users = _roles(client, "archived-access")
    article = _create_article(
        client,
        title="Archived",
        content="c",
        category_id=category.id,
        creator_id=users["ADMIN"].id,
        status=ArticleStatus.ARCHIVED,
    )

    viewer_response = client.get(
        f"/api/v1/articles/{article.id}", headers=_auth_headers(users["VIEWER"])
    )
    editor_response = client.get(
        f"/api/v1/articles/{article.id}", headers=_auth_headers(users["EDITOR"])
    )
    admin_response = client.get(
        f"/api/v1/articles/{article.id}", headers=_auth_headers(users["ADMIN"])
    )

    assert viewer_response.status_code == 404
    assert editor_response.status_code == 404
    assert admin_response.status_code == 200


def test_admin_sees_all_statuses(client: TestClient) -> None:  # TEST-030
    category = _create_category(client, "Admin All")
    admin = _create_user(client, "admin-all-statuses@example.com", UserRole.ADMIN)
    for status in (ArticleStatus.DRAFT, ArticleStatus.PUBLISHED, ArticleStatus.ARCHIVED):
        article = _create_article(
            client,
            title=f"{status.value} Article",
            content="c",
            category_id=category.id,
            creator_id=admin.id,
            status=status,
        )
        response = client.get(f"/api/v1/articles/{article.id}", headers=_auth_headers(admin))
        assert response.status_code == 200


# --- Editing ---------------------------------------------------------------


def test_admin_and_editor_can_edit_permitted_articles(client: TestClient) -> None:
    category = _create_category(client, "Editable")
    users = _roles(client, "editable")
    for role_name in ("ADMIN", "EDITOR"):
        article = _create_article(
            client,
            title="Editable Draft",
            content="c",
            category_id=category.id,
            creator_id=users["ADMIN"].id,
            status=ArticleStatus.DRAFT,
        )
        response = client.patch(
            f"/api/v1/articles/{article.id}",
            json={"title": "Edited Title"},
            headers=_auth_headers(users[role_name]),
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Edited Title"


def test_viewer_cannot_edit_article(client: TestClient) -> None:
    category = _create_category(client, "Viewer Edit Block")
    users = _roles(client, "viewer-edit")
    article = _create_article(
        client,
        title="Published",
        content="c",
        category_id=category.id,
        creator_id=users["ADMIN"].id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.patch(
        f"/api/v1/articles/{article.id}",
        json={"title": "Nope"},
        headers=_auth_headers(users["VIEWER"]),
    )

    assert response.status_code == 403


def test_editor_cannot_edit_archived_article(client: TestClient) -> None:
    category = _create_category(client, "Editor Archived Edit")
    users = _roles(client, "editor-archived-edit")
    article = _create_article(
        client,
        title="Archived",
        content="c",
        category_id=category.id,
        creator_id=users["ADMIN"].id,
        status=ArticleStatus.ARCHIVED,
    )

    response = client.patch(
        f"/api/v1/articles/{article.id}",
        json={"title": "Nope"},
        headers=_auth_headers(users["EDITOR"]),
    )

    assert response.status_code == 404


def test_admin_cannot_edit_archived_article(client: TestClient) -> None:
    category = _create_category(client, "Admin Archived Edit")
    admin = _create_user(client, "admin-archived-edit@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="Archived",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.ARCHIVED,
    )

    response = client.patch(
        f"/api/v1/articles/{article.id}",
        json={"title": "Nope"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 409


# --- Lifecycle: publish -----------------------------------------------------


def test_draft_can_be_published_and_records_publisher_and_timestamp(
    client: TestClient,
) -> None:  # TEST-018
    category = _create_category(client, "Publish")
    editor = _create_user(client, "editor-publish@example.com", UserRole.EDITOR)
    article = _create_article(
        client,
        title="To Publish",
        content="c",
        category_id=category.id,
        creator_id=editor.id,
        status=ArticleStatus.DRAFT,
    )

    response = client.post(f"/api/v1/articles/{article.id}/publish", headers=_auth_headers(editor))

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "PUBLISHED"
    assert body["published_at"] is not None

    db = client.session_factory()
    try:
        row = db.query(Article).filter(Article.id == article.id).first()
        assert row.published_by == editor.id
        assert row.published_at is not None
    finally:
        db.close()


def test_invalid_publish_transition_is_rejected(client: TestClient) -> None:  # TEST-020
    category = _create_category(client, "Invalid Publish")
    admin = _create_user(client, "admin-invalid-publish@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="Already Published",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(f"/api/v1/articles/{article.id}/publish", headers=_auth_headers(admin))

    assert response.status_code == 409


# --- Lifecycle: archive ------------------------------------------------------


def test_admin_can_archive_published_and_records_archiver_and_timestamp(
    client: TestClient,
) -> None:  # TEST-019
    category = _create_category(client, "Archive")
    admin = _create_user(client, "admin-archive@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="To Archive",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(f"/api/v1/articles/{article.id}/archive", headers=_auth_headers(admin))

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ARCHIVED"
    assert body["archived_at"] is not None

    db = client.session_factory()
    try:
        row = db.query(Article).filter(Article.id == article.id).first()
        assert row.archived_by == admin.id
        assert row.archived_at is not None
    finally:
        db.close()


def test_editor_and_viewer_cannot_archive_ac009(client: TestClient) -> None:  # TEST-021
    category = _create_category(client, "Archive Block")
    users = _roles(client, "archive-block")
    for role_name in ("EDITOR", "VIEWER"):
        article = _create_article(
            client,
            title="Blocked Archive",
            content="c",
            category_id=category.id,
            creator_id=users["ADMIN"].id,
            status=ArticleStatus.PUBLISHED,
        )
        response = client.post(
            f"/api/v1/articles/{article.id}/archive", headers=_auth_headers(users[role_name])
        )
        assert response.status_code == 403


# --- Lifecycle: soft delete --------------------------------------------------


def test_admin_can_soft_delete_and_row_remains_in_database(client: TestClient) -> None:
    category = _create_category(client, "Soft Delete")
    admin = _create_user(client, "admin-soft-delete@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="To Delete",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.delete(f"/api/v1/articles/{article.id}", headers=_auth_headers(admin))

    assert response.status_code == 200
    assert response.json() == {"id": article.id, "is_deleted": True}

    db = client.session_factory()
    try:
        row = db.query(Article).filter(Article.id == article.id).first()
        assert row is not None
        assert row.is_deleted is True
    finally:
        db.close()


def test_deleted_article_disappears_from_api_results(client: TestClient) -> None:
    category = _create_category(client, "Deleted Disappears")
    admin = _create_user(client, "admin-deleted-disappears@example.com", UserRole.ADMIN)
    article = _create_article(
        client,
        title="Will Vanish",
        content="c",
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    client.delete(f"/api/v1/articles/{article.id}", headers=_auth_headers(admin))

    list_response = client.get("/api/v1/articles", headers=_auth_headers(admin))
    detail_response = client.get(f"/api/v1/articles/{article.id}", headers=_auth_headers(admin))

    assert "Will Vanish" not in [item["title"] for item in list_response.json()["items"]]
    assert detail_response.status_code == 404
