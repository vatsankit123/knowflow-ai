"""CORS allowlist tests mapped to SEC-005 / TEST-048.

CORS is a transport-layer control evaluated against preflight (OPTIONS)
requests; a configured-origin check and an unconfigured-origin check
together prove allow_origins is a real allowlist, not "*".
"""

from fastapi.testclient import TestClient

from app.core.config import settings


def test_cors_allows_configured_frontend_origin(client: TestClient) -> None:  # TEST-048
    response = client.options(
        "/health",
        headers={
            "Origin": settings.CORS_ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.headers.get("access-control-allow-origin") == settings.CORS_ALLOWED_ORIGIN


def test_cors_does_not_allow_unconfigured_origin(client: TestClient) -> None:  # TEST-048
    response = client.options(
        "/health",
        headers={
            "Origin": "http://not-the-configured-origin.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert "access-control-allow-origin" not in response.headers
