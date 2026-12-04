"""Category endpoint tests (TASK-004): list/get/create/update/deactivate.

FR-009..FR-014, AC-004, AC-005.
"""

import pytest
from fastapi.testclient import TestClient

from app.core.exceptions import ConflictError
from app.core.security import create_access_token, hash_password
from app.models.category import Category
from app.models.enums import UserRole
from app.models.user import User
from app.services.category_service import assert_category_assignable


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


def _token_for(user: User) -> str:
    return create_access_token(user_id=user.id, role=user.role.value)


def _auth_headers(user: User) -> dict:
    return {"Authorization": f"Bearer {_token_for(user)}"}


def _create_category(client: TestClient, name: str = "Setup", is_active: bool = True) -> Category:
    db = client.session_factory()
    try:
        category = Category(name=name, description="desc", is_active=is_active)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    finally:
        db.close()


def test_authenticated_roles_can_list_active_categories(client: TestClient) -> None:  # FR-012
    _create_category(client, name="Setup")
    for role in (UserRole.ADMIN, UserRole.EDITOR, UserRole.VIEWER):
        user = _create_user(client, email=f"list-{role.value}@example.com", role=role)

        response = client.get("/api/v1/categories", headers=_auth_headers(user))

        assert response.status_code == 200
        names = [c["name"] for c in response.json()]
        assert "Setup" in names


def test_list_categories_unauthenticated_returns_401(client: TestClient) -> None:
    response = client.get("/api/v1/categories")

    assert response.status_code == 401


def test_admin_creates_category_ac004(client: TestClient) -> None:  # TEST-008
    admin = _create_user(client, email="admin-create@example.com", role=UserRole.ADMIN)

    response = client.post(
        "/api/v1/categories",
        json={"name": "  New Category  ", "description": "A description"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "New Category"
    assert body["is_active"] is True


def test_editor_forbidden_from_creating_category_ac005(client: TestClient) -> None:  # TEST-009
    editor = _create_user(client, email="editor-create@example.com", role=UserRole.EDITOR)

    response = client.post(
        "/api/v1/categories",
        json={"name": "Editor Category"},
        headers=_auth_headers(editor),
    )

    assert response.status_code == 403


def test_viewer_forbidden_from_creating_category(client: TestClient) -> None:
    viewer = _create_user(client, email="viewer-create@example.com", role=UserRole.VIEWER)

    response = client.post(
        "/api/v1/categories",
        json={"name": "Viewer Category"},
        headers=_auth_headers(viewer),
    )

    assert response.status_code == 403


def test_empty_name_is_rejected(client: TestClient) -> None:  # FR-014 (input validation)
    admin = _create_user(client, email="admin-empty@example.com", role=UserRole.ADMIN)

    response = client.post(
        "/api/v1/categories",
        json={"name": "   "},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 400


def test_duplicate_category_name_returns_409(client: TestClient) -> None:  # TEST-013
    admin = _create_user(client, email="admin-dup@example.com", role=UserRole.ADMIN)
    _create_category(client, name="Troubleshooting")

    response = client.post(
        "/api/v1/categories",
        json={"name": "troubleshooting"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 409


def test_admin_retrieves_active_category(client: TestClient) -> None:
    admin = _create_user(client, email="admin-get@example.com", role=UserRole.ADMIN)
    category = _create_category(client, name="Retrievable")

    response = client.get(f"/api/v1/categories/{category.id}", headers=_auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["name"] == "Retrievable"


def test_missing_category_returns_404(client: TestClient) -> None:
    admin = _create_user(client, email="admin-missing@example.com", role=UserRole.ADMIN)

    response = client.get("/api/v1/categories/999999", headers=_auth_headers(admin))

    assert response.status_code == 404


def test_inactive_category_returns_404(client: TestClient) -> None:  # TEST-012
    admin = _create_user(client, email="admin-inactive@example.com", role=UserRole.ADMIN)
    category = _create_category(client, name="Inactive One", is_active=False)

    response = client.get(f"/api/v1/categories/{category.id}", headers=_auth_headers(admin))

    assert response.status_code == 404


def test_admin_updates_category(client: TestClient) -> None:
    admin = _create_user(client, email="admin-update@example.com", role=UserRole.ADMIN)
    category = _create_category(client, name="Original Name")

    response = client.patch(
        f"/api/v1/categories/{category.id}",
        json={"name": "Updated Name", "description": "Updated description"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Updated Name"
    assert body["description"] == "Updated description"


def test_duplicate_name_on_update_returns_409(client: TestClient) -> None:
    admin = _create_user(client, email="admin-update-dup@example.com", role=UserRole.ADMIN)
    _create_category(client, name="Existing Name")
    other = _create_category(client, name="Other Name")

    response = client.patch(
        f"/api/v1/categories/{other.id}",
        json={"name": "existing name"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 409


def test_editor_and_viewer_cannot_update_category(client: TestClient) -> None:
    category = _create_category(client, name="Protected From Update")
    for role in (UserRole.EDITOR, UserRole.VIEWER):
        user = _create_user(client, email=f"update-{role.value}@example.com", role=role)

        response = client.patch(
            f"/api/v1/categories/{category.id}",
            json={"name": "Attempted Rename"},
            headers=_auth_headers(user),
        )

        assert response.status_code == 403


def test_admin_deactivates_category(client: TestClient) -> None:  # TEST-010
    admin = _create_user(client, email="admin-deactivate@example.com", role=UserRole.ADMIN)
    category = _create_category(client, name="To Deactivate")

    response = client.delete(f"/api/v1/categories/{category.id}", headers=_auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["is_active"] is False

    db = client.session_factory()
    try:
        row = db.query(Category).filter(Category.id == category.id).first()
        assert row is not None
        assert row.is_active is False
    finally:
        db.close()


def test_deactivated_category_disappears_from_list(client: TestClient) -> None:  # TEST-011
    admin = _create_user(client, email="admin-list-deact@example.com", role=UserRole.ADMIN)
    category = _create_category(client, name="Will Be Deactivated")

    client.delete(f"/api/v1/categories/{category.id}", headers=_auth_headers(admin))
    response = client.get("/api/v1/categories", headers=_auth_headers(admin))

    assert response.status_code == 200
    names = [c["name"] for c in response.json()]
    assert "Will Be Deactivated" not in names


def test_deactivated_category_detail_returns_404(client: TestClient) -> None:
    admin = _create_user(client, email="admin-detail-deact@example.com", role=UserRole.ADMIN)
    category = _create_category(client, name="Gone After Deactivation")

    client.delete(f"/api/v1/categories/{category.id}", headers=_auth_headers(admin))
    response = client.get(f"/api/v1/categories/{category.id}", headers=_auth_headers(admin))

    assert response.status_code == 404


def test_editor_and_viewer_cannot_deactivate_category(client: TestClient) -> None:
    category = _create_category(client, name="Protected From Deactivation")
    for role in (UserRole.EDITOR, UserRole.VIEWER):
        user = _create_user(client, email=f"deactivate-{role.value}@example.com", role=role)

        response = client.delete(f"/api/v1/categories/{category.id}", headers=_auth_headers(user))

        assert response.status_code == 403


def test_inactive_category_rejected_on_assignment(client: TestClient) -> None:  # TEST-012
    category = _create_category(client, name="Inactive For Assignment", is_active=False)

    db = client.session_factory()
    try:
        with pytest.raises(ConflictError):
            assert_category_assignable(db, category.id)
    finally:
        db.close()
