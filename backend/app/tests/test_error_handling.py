"""Safe error responses (TASK-009; SEC-006, TEST-049, SEC-008).

An unexpected server error must return the generic error shape without
leaking exception text, file paths, or stack traces to the client.
"""

from fastapi.testclient import TestClient

from app.main import app

SECRET_DETAIL = "db password=hunter2 at /srv/knowflow/internal/secrets.py"


def test_unexpected_error_returns_safe_generic_response_sec006(client: TestClient) -> None:
    def boom() -> None:
        raise RuntimeError(SECRET_DETAIL)

    app.add_api_route("/__test_boom__", boom, methods=["GET"])
    try:
        # raise_server_exceptions=False so the app's own handler produces the response.
        safe_client = TestClient(app, raise_server_exceptions=False)
        response = safe_client.get("/__test_boom__")
    finally:
        app.router.routes[:] = [
            route for route in app.router.routes if getattr(route, "path", "") != "/__test_boom__"
        ]

    assert response.status_code == 500
    assert response.json() == {
        "error": {"code": "INTERNAL_ERROR", "message": "An unexpected error occurred."}
    }
    assert SECRET_DETAIL not in response.text
    assert "Traceback" not in response.text


def test_validation_errors_use_standard_error_shape_sec006(client: TestClient) -> None:
    response = client.post("/api/v1/auth/login", json={"email": "only-email@example.com"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
