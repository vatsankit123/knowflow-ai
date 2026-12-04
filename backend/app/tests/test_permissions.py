"""`require_role` / `get_current_user` isolation tests (TASK-003, TEST-006/007).

Uses a throwaway test-local FastAPI app + route so this dependency is
proven without depending on business endpoints that do not exist yet
(per tasks/TASK-003-authentication.md §10 step 9).
"""

from collections.abc import Generator

import pytest
from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401 - register all models on Base.metadata
from app.api.dependencies import CurrentUser, require_role
from app.core.exceptions import AuthenticationError, ForbiddenError
from app.core.security import create_access_token, hash_password
from app.database.base import Base
from app.database.session import enable_sqlite_foreign_keys, get_db
from app.models.article import Article
from app.models.category import Category
from app.models.enums import ArticleStatus, UserRole
from app.models.user import User


@pytest.fixture
def permissions_client() -> Generator[TestClient, None, None]:
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    enable_sqlite_foreign_keys(test_engine)
    Base.metadata.create_all(bind=test_engine)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    test_app = FastAPI()

    @test_app.exception_handler(AuthenticationError)
    async def _handle_auth_error(request, exc: AuthenticationError):
        return JSONResponse(status_code=401, content={"error": {"message": exc.message}})

    @test_app.exception_handler(ForbiddenError)
    async def _handle_forbidden_error(request, exc: ForbiddenError):
        return JSONResponse(status_code=403, content={"error": {"message": exc.message}})

    def override_get_db() -> Generator:
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    test_app.dependency_overrides[get_db] = override_get_db

    @test_app.get("/protected")
    def protected_route(current_user: CurrentUser) -> dict:
        return {"id": current_user.id}

    @test_app.get("/admin-only", dependencies=[Depends(require_role(UserRole.ADMIN))])
    def admin_only_route() -> dict:
        return {"ok": True}

    db = TestSessionLocal()
    admin = User(
        name="Admin",
        email="admin@perm.test",
        password_hash=hash_password("AdminPass123!"),
        role=UserRole.ADMIN,
    )
    editor = User(
        name="Editor",
        email="editor@perm.test",
        password_hash=hash_password("EditorPass123!"),
        role=UserRole.EDITOR,
    )
    viewer = User(
        name="Viewer",
        email="viewer@perm.test",
        password_hash=hash_password("ViewerPass123!"),
        role=UserRole.VIEWER,
    )
    db.add_all([admin, editor, viewer])
    db.commit()
    for user in (admin, editor, viewer):
        db.refresh(user)
    db.close()

    test_client = TestClient(test_app)
    test_client.user_ids = {"ADMIN": admin.id, "EDITOR": editor.id, "VIEWER": viewer.id}
    with test_client:
        yield test_client
    test_engine.dispose()


def _token_for(client: TestClient, role_key: str) -> str:
    from app.core.security import create_access_token

    return create_access_token(user_id=client.user_ids[role_key], role=role_key)


def test_protected_route_without_token_returns_401(
    permissions_client: TestClient,
) -> None:  # TEST-006
    response = permissions_client.get("/protected")

    assert response.status_code == 401


def test_require_role_rejects_disallowed_role_403(
    permissions_client: TestClient,
) -> None:  # TEST-007
    editor_token = _token_for(permissions_client, "EDITOR")
    viewer_token = _token_for(permissions_client, "VIEWER")

    editor_response = permissions_client.get(
        "/admin-only", headers={"Authorization": f"Bearer {editor_token}"}
    )
    viewer_response = permissions_client.get(
        "/admin-only", headers={"Authorization": f"Bearer {viewer_token}"}
    )

    assert editor_response.status_code == 403
    assert viewer_response.status_code == 403


def test_require_role_allows_admin(permissions_client: TestClient) -> None:
    admin_token = _token_for(permissions_client, "ADMIN")

    response = permissions_client.get(
        "/admin-only", headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}


# --- TASK-005: article-specific 403 cases against the real app -----------


def _create_user_for_article_perms(client: TestClient, email: str, role: UserRole) -> User:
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


def _create_category_for_article_perms(client: TestClient, name: str) -> Category:
    db = client.session_factory()
    try:
        category = Category(name=name, is_active=True)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    finally:
        db.close()


def _create_article_for_article_perms(
    client: TestClient, *, category_id: int, creator_id: int, status: ArticleStatus
):
    db = client.session_factory()
    try:
        article = Article(
            title="Permission Fixture",
            content="content",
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


def _article_auth_headers(user: User) -> dict:
    token = create_access_token(user_id=user.id, role=user.role.value)
    return {"Authorization": f"Bearer {token}"}


def test_viewer_cannot_create_article_real_endpoint(client: TestClient) -> None:
    category = _create_category_for_article_perms(client, "Perm Create")
    viewer = _create_user_for_article_perms(
        client, "viewer-perm-create@example.com", UserRole.VIEWER
    )

    response = client.post(
        "/api/v1/articles",
        json={"title": "x", "content": "y", "category_id": category.id},
        headers=_article_auth_headers(viewer),
    )

    assert response.status_code == 403


def test_viewer_cannot_edit_article_real_endpoint(client: TestClient) -> None:
    category = _create_category_for_article_perms(client, "Perm Edit")
    admin = _create_user_for_article_perms(client, "admin-perm-edit@example.com", UserRole.ADMIN)
    viewer = _create_user_for_article_perms(client, "viewer-perm-edit@example.com", UserRole.VIEWER)
    article = _create_article_for_article_perms(
        client, category_id=category.id, creator_id=admin.id, status=ArticleStatus.PUBLISHED
    )

    response = client.patch(
        f"/api/v1/articles/{article.id}",
        json={"title": "nope"},
        headers=_article_auth_headers(viewer),
    )

    assert response.status_code == 403


def test_viewer_cannot_publish_article_real_endpoint(client: TestClient) -> None:
    category = _create_category_for_article_perms(client, "Perm Publish")
    admin = _create_user_for_article_perms(client, "admin-perm-publish@example.com", UserRole.ADMIN)
    viewer = _create_user_for_article_perms(
        client, "viewer-perm-publish@example.com", UserRole.VIEWER
    )
    article = _create_article_for_article_perms(
        client, category_id=category.id, creator_id=admin.id, status=ArticleStatus.DRAFT
    )

    response = client.post(
        f"/api/v1/articles/{article.id}/publish", headers=_article_auth_headers(viewer)
    )

    assert response.status_code == 403


def test_editor_cannot_archive_article_real_endpoint(client: TestClient) -> None:
    category = _create_category_for_article_perms(client, "Perm Archive")
    admin = _create_user_for_article_perms(client, "admin-perm-archive@example.com", UserRole.ADMIN)
    editor = _create_user_for_article_perms(
        client, "editor-perm-archive@example.com", UserRole.EDITOR
    )
    article = _create_article_for_article_perms(
        client, category_id=category.id, creator_id=admin.id, status=ArticleStatus.PUBLISHED
    )

    response = client.post(
        f"/api/v1/articles/{article.id}/archive", headers=_article_auth_headers(editor)
    )

    assert response.status_code == 403


def test_editor_cannot_delete_article_real_endpoint(client: TestClient) -> None:
    category = _create_category_for_article_perms(client, "Perm Delete")
    admin = _create_user_for_article_perms(client, "admin-perm-delete@example.com", UserRole.ADMIN)
    editor = _create_user_for_article_perms(
        client, "editor-perm-delete@example.com", UserRole.EDITOR
    )
    article = _create_article_for_article_perms(
        client, category_id=category.id, creator_id=admin.id, status=ArticleStatus.PUBLISHED
    )

    response = client.delete(
        f"/api/v1/articles/{article.id}", headers=_article_auth_headers(editor)
    )

    assert response.status_code == 403
