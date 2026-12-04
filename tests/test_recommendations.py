from fastapi.testclient import TestClient

from app.main import app


def test_recommendations_accept_an_empty_item_collection() -> None:
    client = TestClient(app)

    response = client.post(
        "/recommendations",
        json={"referenceDate": "2026-12-04", "items": []},
    )

    assert response.status_code == 200
    assert response.json() == {"recommendations": []}


def test_recommendations_reject_invalid_input_before_inference() -> None:
    client = TestClient(app)

    response = client.post(
        "/recommendations",
        json={"referenceDate": "2026-12-04", "items": [{"currentStock": -1}]},
    )

    assert response.status_code == 422
