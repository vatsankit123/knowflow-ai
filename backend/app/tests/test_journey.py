"""End-to-end success journey over the real HTTP API (TASK-009).

AC-032 (full journey) composed of AC-001, AC-011, AC-012, AC-013, AC-018,
AC-019, AC-022, AC-025, AC-027, AC-030; FR-001, FR-032, FR-018, AI-002, AI-003.

Every step goes through the public endpoints with real JWT logins; nothing is
seeded behind the API's back except the three users and one category (there
is no public sign-up or category-bootstrap endpoint for a fresh database).
"""

from fastapi.testclient import TestClient

from app.core.security import hash_password
from app.models.category import Category
from app.models.enums import UserRole
from app.models.user import User

PASSWORD = "JourneyPass123!"
QUESTION = "How should I rotate API keys without downtime?"
NO_INFO = "I could not find this information in the published knowledge base."

ARTICLE_V1 = (
    "## Overview\n\nRotate API keys quarterly. Generate a replacement key, deploy it to every "
    "service, then revoke the old key only after traffic has moved over."
)
ARTICLE_V2 = (
    "## Overview\n\nRotate API keys every 90 days. Generate a replacement key, deploy it to "
    "every service, then revoke the old key only after traffic has moved over."
)


def _seed_users_and_category(client: TestClient) -> int:
    db = client.session_factory()
    try:
        for role in UserRole:
            db.add(
                User(
                    name=f"{role.value} Journey",
                    email=f"{role.value.lower()}@journey.test",
                    password_hash=hash_password(PASSWORD),
                    role=role,
                )
            )
        category = Category(name="Best Practices", is_active=True)
        db.add(category)
        db.commit()
        return category.id
    finally:
        db.close()


def _login(client: TestClient, role: UserRole) -> dict:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": f"{role.value.lower()}@journey.test", "password": PASSWORD},
    )
    assert response.status_code == 200  # AC-001
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_full_success_journey_ac032(client: TestClient) -> None:
    category_id = _seed_users_and_category(client)
    editor = _login(client, UserRole.EDITOR)
    viewer = _login(client, UserRole.VIEWER)
    admin = _login(client, UserRole.ADMIN)

    # 1. Editor drafts an article.
    created = client.post(
        "/api/v1/articles",
        headers=editor,
        json={
            "title": "Rotating API Keys Safely",
            "content": ARTICLE_V1,
            "category_id": category_id,
            "tags": ["security"],
        },
    )
    assert created.status_code == 201
    article_id = created.json()["id"]
    assert created.json()["status"] == "DRAFT"

    # 2. Viewer cannot see or open the draft; the agent cannot retrieve it (AC-012, AI-002).
    assert client.get("/api/v1/articles", headers=viewer).json()["total"] == 0
    assert client.get(f"/api/v1/articles/{article_id}", headers=viewer).status_code == 404
    draft_answer = client.post("/api/v1/agent/ask", headers=viewer, json={"question": QUESTION})
    assert draft_answer.json()["grounded"] is False

    # 3. Editor publishes (AC-018).
    published = client.post(f"/api/v1/articles/{article_id}/publish", headers=editor)
    assert published.status_code == 200
    assert published.json()["status"] == "PUBLISHED"

    # 4. Viewer finds it by search and opens it (AC-011).
    found = client.get("/api/v1/articles", headers=viewer, params={"search": "API keys"})
    assert [item["id"] for item in found.json()["items"]] == [article_id]
    assert client.get(f"/api/v1/articles/{article_id}", headers=viewer).status_code == 200

    # 5-6. Viewer asks the Knowledge Agent: grounded answer with a source link (AC-025).
    grounded = client.post("/api/v1/agent/ask", headers=viewer, json={"question": QUESTION}).json()
    assert grounded["grounded"] is True
    assert grounded["sources"][0]["article_id"] == article_id
    assert grounded["sources"][0]["url"] == f"/articles/{article_id}"

    # 7. Editor updates the article; the previous version is preserved (AC-022).
    updated = client.patch(
        f"/api/v1/articles/{article_id}",
        headers=editor,
        json={"content": ARTICLE_V2, "change_summary": "Clarified 90 day cadence"},
    )
    assert updated.status_code == 200
    versions = client.get(f"/api/v1/articles/{article_id}/versions", headers=editor).json()
    assert any(ARTICLE_V1 in version["content_snapshot"] for version in versions)
    assert client.get(f"/api/v1/articles/{article_id}/versions", headers=viewer).status_code == 403

    # 8. Admin archives the article (AC-019).
    archived = client.post(f"/api/v1/articles/{article_id}/archive", headers=admin)
    assert archived.status_code == 200
    assert archived.json()["status"] == "ARCHIVED"

    # 9. Viewer and the Knowledge Agent can no longer reach it (AC-013, AC-027, AC-030).
    assert client.get(f"/api/v1/articles/{article_id}", headers=viewer).status_code == 404
    after = client.post("/api/v1/agent/ask", headers=viewer, json={"question": QUESTION}).json()
    assert after["grounded"] is False
    assert after["sources"] == []
    assert after["answer"] == NO_INFO
    # Admin keeps direct access to archived content for management (ADR-002).
    assert client.get(f"/api/v1/articles/{article_id}", headers=admin).status_code == 200
