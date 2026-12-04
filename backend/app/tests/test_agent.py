"""Knowledge Agent tests (TASK-007): grounding, visibility, thresholding, RBAC.

FR-038..FR-043, AI-001..AI-010, AC-025..AC-031.
"""

from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.models.article import Article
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


def _create_category(client: TestClient, name: str) -> Category:
    db = client.session_factory()
    try:
        category = Category(name=name, is_active=True)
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
    status: ArticleStatus,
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


KUBERNETES_CONTENT = (
    "Kubernetes networking relies on a flat pod network. Every pod gets its "
    "own IP address, and the CNI plugin is responsible for routing traffic "
    "between nodes.\n\n"
    "Services provide a stable virtual IP and DNS name in front of a set of "
    "pods, load balancing requests across healthy replicas automatically."
)

IRRELEVANT_QUESTION = "What is the airspeed velocity of an unladen swallow?"


def _setup_user_and_category(client: TestClient, prefix: str) -> tuple[User, Category]:
    admin = _create_user(client, f"{prefix}-admin@example.com", UserRole.ADMIN)
    category = _create_category(client, f"{prefix} Category")
    return admin, category


def test_authentication_is_required(client: TestClient) -> None:
    response = client.post("/api/v1/agent/ask", json={"question": "Anything?"})

    assert response.status_code == 401


def test_ask_valid_question(client: TestClient) -> None:  # TEST-035
    admin, category = _setup_user_and_category(client, "valid-question")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["grounded"] is True
    assert body["sources"]


def test_reject_empty_question(client: TestClient) -> None:  # TEST-036
    admin = _create_user(client, "admin-empty-question@example.com", UserRole.ADMIN)

    response = client.post(
        "/api/v1/agent/ask", json={"question": "   "}, headers=_auth_headers(admin)
    )

    assert response.status_code == 400


def test_published_article_retrievable_ac025(client: TestClient) -> None:  # TEST-037
    admin, category = _setup_user_and_category(client, "published-retrievable")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes service load balancing work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["grounded"] is True
    assert body["sources"][0]["title"] == "Kubernetes Networking"


def test_draft_article_never_retrieved_ac026(client: TestClient) -> None:  # TEST-038
    admin, category = _setup_user_and_category(client, "draft-never-retrieved")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.DRAFT,
    )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["grounded"] is False
    assert body["sources"] == []


def test_archived_article_never_retrieved_ac027(client: TestClient) -> None:  # TEST-039
    admin, category = _setup_user_and_category(client, "archived-never-retrieved")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.ARCHIVED,
    )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["grounded"] is False


def test_soft_deleted_article_never_retrieved(client: TestClient) -> None:
    admin, category = _setup_user_and_category(client, "soft-deleted-never-retrieved")
    db = client.session_factory()
    try:
        article = Article(
            title="Kubernetes Networking",
            content=KUBERNETES_CONTENT,
            category_id=category.id,
            status=ArticleStatus.PUBLISHED,
            created_by=admin.id,
            updated_by=admin.id,
            is_deleted=True,
        )
        db.add(article)
        db.commit()
    finally:
        db.close()

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["grounded"] is False


def test_no_hardcoded_answer_map(client: TestClient) -> None:  # TEST-040
    admin, category = _setup_user_and_category(client, "no-hardcoded-answer")
    article = _create_article(
        client,
        title="Deployment Guide",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    first = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )
    first_answer = first.json()["answer"]

    db = client.session_factory()
    try:
        row = db.query(Article).filter(Article.id == article.id).first()
        row.content = (
            "Deployment rollouts in Kubernetes use a RollingUpdate strategy by "
            "default, replacing old pods with new ones gradually while "
            "respecting maxUnavailable and maxSurge settings."
        )
        db.commit()
    finally:
        db.close()

    second = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )
    second_answer = second.json()["answer"]

    assert first_answer != second_answer


def test_irrelevant_question_grounded_false_ac028(client: TestClient) -> None:  # TEST-041
    admin, category = _setup_user_and_category(client, "irrelevant-question")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(
        "/api/v1/agent/ask", json={"question": IRRELEVANT_QUESTION}, headers=_auth_headers(admin)
    )

    assert response.status_code == 200
    body = response.json()
    assert body["grounded"] is False
    assert body["sources"] == []
    assert body["answer"] == "I could not find this information in the published knowledge base."


def test_grounded_answer_has_valid_1_to_3_sources_ac029(client: TestClient) -> None:  # TEST-042
    admin, category = _setup_user_and_category(client, "valid-sources")
    article = _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    sources = response.json()["sources"]
    assert 1 <= len(sources) <= 3
    source = sources[0]
    assert source["article_id"] == article.id
    assert source["title"] == "Kubernetes Networking"
    assert isinstance(source["excerpt"], str)
    assert source["excerpt"]
    assert 0.0 <= source["relevance_score"] <= 1.0
    assert source["url"] == f"/articles/{article.id}"


def test_no_more_than_three_distinct_sources(client: TestClient) -> None:
    admin, category = _setup_user_and_category(client, "max-three-sources")
    for i in range(5):
        _create_article(
            client,
            title=f"Kubernetes Networking Guide {i}",
            content=KUBERNETES_CONTENT,
            category_id=category.id,
            creator_id=admin.id,
            status=ArticleStatus.PUBLISHED,
        )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    sources = response.json()["sources"]
    assert len(sources) <= 3
    assert len({s["article_id"] for s in sources}) == len(sources)


def test_archiving_removes_article_from_later_retrieval_ac030(
    client: TestClient,
) -> None:  # TEST-043
    admin, category = _setup_user_and_category(client, "archive-removes")
    article = _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    before = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )
    assert before.json()["grounded"] is True

    client.post(f"/api/v1/articles/{article.id}/archive", headers=_auth_headers(admin))

    after = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert after.json()["grounded"] is False


def test_soft_deleting_removes_article_from_later_retrieval(client: TestClient) -> None:
    admin, category = _setup_user_and_category(client, "delete-removes")
    article = _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    before = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )
    assert before.json()["grounded"] is True

    client.delete(f"/api/v1/articles/{article.id}", headers=_auth_headers(admin))

    after = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert after.json()["grounded"] is False


def test_works_without_llm_api_key_ac031(client: TestClient) -> None:  # TEST-044
    assert settings.LLM_ENABLED is False
    assert settings.LLM_API_KEY is None

    admin, category = _setup_user_and_category(client, "no-llm-key")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["grounded"] is True


def test_similarity_threshold_configurable_via_env(client: TestClient, monkeypatch) -> None:
    admin, category = _setup_user_and_category(client, "threshold-configurable")
    _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    monkeypatch.setattr(settings, "AI_SIMILARITY_THRESHOLD", 0.99)

    response = client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    assert response.status_code == 200
    assert response.json()["grounded"] is False


def test_ask_does_not_modify_article_data(client: TestClient) -> None:
    admin, category = _setup_user_and_category(client, "read-only")
    article = _create_article(
        client,
        title="Kubernetes Networking",
        content=KUBERNETES_CONTENT,
        category_id=category.id,
        creator_id=admin.id,
        status=ArticleStatus.PUBLISHED,
    )

    client.post(
        "/api/v1/agent/ask",
        json={"question": "How does Kubernetes pod networking work?"},
        headers=_auth_headers(admin),
    )

    db = client.session_factory()
    try:
        row = db.query(Article).filter(Article.id == article.id).first()
        assert row.title == "Kubernetes Networking"
        assert row.content == KUBERNETES_CONTENT
        assert row.status == ArticleStatus.PUBLISHED
        assert row.version_number == 1
    finally:
        db.close()
