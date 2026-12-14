from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_returns_ok() -> None:
    """The public health endpoint confirms that the service starts."""
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["content-type"] == "application/json"


def test_unknown_route_returns_http_baseline_not_found() -> None:
    """An unknown route is an HTTP baseline 404, not a business payload."""
    client = TestClient(app)

    response = client.get("/__baseline_missing__")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}
    assert response.headers["content-type"] == "application/json"

    health_response = client.get("/health")
    assert health_response.status_code == 200
    assert health_response.json() == {"status": "ok"}


def test_health_post_returns_http_baseline_method_not_allowed() -> None:
    """A disallowed method is an HTTP baseline 405, not a server error."""
    client = TestClient(app)

    response = client.post("/health")

    assert response.status_code == 405
    assert response.json() == {"detail": "Method Not Allowed"}
    assert response.headers["content-type"] == "application/json"
    assert response.headers["allow"] == "GET"

    health_response = client.get("/health")
    assert health_response.status_code == 200
    assert health_response.json() == {"status": "ok"}
