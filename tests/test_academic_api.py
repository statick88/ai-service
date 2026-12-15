import copy
import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.main import app

FIXTURES = Path(__file__).parent / "fixtures"
PAYLOAD_MARKER = "PAYLOAD_VALUE_MUST_NOT_APPEAR_IN_ERRORS"
INTERNAL_MARKER = "INTERNAL_TRACE_MUST_NOT_APPEAR"


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.chdir(tmp_path)
    with TestClient(app) as instance:
        yield instance
    assert list(tmp_path.iterdir()) == []


def assert_error(response: Response, code: int, errors: list[str]) -> None:
    assert response.status_code == code
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"errors": errors}
    assert PAYLOAD_MARKER not in response.text
    assert INTERNAL_MARKER not in response.text
    assert "traceback" not in response.text.lower()


def test_valid_snapshot_returns_existing_nontrained_record(client: TestClient) -> None:
    path = FIXTURES / "prepare-valid.json"
    before = path.read_bytes()
    payload = json.loads(before)
    original = copy.deepcopy(payload)
    response = client.post("/academic/prototype", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == json.loads((FIXTURES / "academic-reference.json").read_text())
    assert payload == original and path.read_bytes() == before


@pytest.mark.parametrize("failure", ["quantity", "extra_field"])
def test_structural_errors_never_reflect_body_values(client: TestClient, failure: str) -> None:
    payload = json.loads((FIXTURES / "prepare-valid.json").read_text())
    payload["products"][0]["name"] = PAYLOAD_MARKER
    if failure == "quantity":
        payload["orders"][0]["quantity"] = 0
        errors = ["orders[0].quantity: expected integer between 1 and 2147483647"]
    else:
        payload["products"][0]["private_note"] = PAYLOAD_MARKER
        errors = ["products[0]: expected fields category,id,name"]
    original = copy.deepcopy(payload)
    assert_error(client.post("/academic/prototype", json=payload), 422, errors)
    assert payload == original


@pytest.mark.parametrize("raw", [b'{"value":"PAYLOAD_VALUE_MUST_NOT_APPEAR_IN_ERRORS",}', b"\xff"])
def test_malformed_json_is_local_generic_error(client: TestClient, raw: bytes) -> None:
    response = client.post(
        "/academic/prototype", content=raw, headers={"content-type": "application/json"},
    )
    assert_error(response, 422, ["invalid_json"])


@pytest.mark.parametrize(
    ("quantity", "malformed", "expected"),
    [
        (0, None, b'{"errors":["orders[0].quantity: expected integer between 1 and 2147483647"]}'),
        (None, b'{"orders":', b'{"errors":["invalid_json"]}'),
    ],
)
def test_rejected_public_input_never_reaches_record(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, quantity: int | None,
    malformed: bytes | None, expected: bytes,
) -> None:
    calls = 0

    def fail_if_called(_batch: object) -> dict[str, object]:
        nonlocal calls
        calls += 1
        raise AssertionError("record must not receive rejected input")

    monkeypatch.setattr("app.academic_api.record", fail_if_called)
    path = FIXTURES / "prepare-valid.json"
    before = path.read_bytes()
    payload = json.loads(before)
    if quantity is not None:
        payload["orders"][0]["quantity"] = quantity
    original = copy.deepcopy(payload)
    content = malformed if malformed is not None else json.dumps(payload).encode()

    response = client.post(
        "/academic/prototype", content=content, headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/json"
    assert response.content == expected
    assert calls == 0
    assert payload == original and path.read_bytes() == before


def test_empty_orders_returns_both_existing_abstentions(client: TestClient) -> None:
    payload = json.loads((FIXTURES / "prepare-valid.json").read_text())
    payload["orders"], payload["distributions"] = [], []
    original = copy.deepcopy(payload)
    expected = json.loads((FIXTURES / "academic-reference.json").read_text())
    abstention = {
        "status": "abstain", "product_id": None,
        "order_record_count": None, "reason": "no_order_records",
    }
    expected.update(input=payload, prototype=abstention, baseline=abstention)
    response = client.post("/academic/prototype", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == expected and payload == original


def test_unexpected_processing_error_is_sanitized(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture,
) -> None:
    payload = json.loads((FIXTURES / "prepare-valid.json").read_text())
    assert client.post("/academic/prototype", json=payload).status_code == 200

    def fail(_batch: object) -> dict[str, object]:
        raise RuntimeError(INTERNAL_MARKER)

    monkeypatch.setattr("app.academic_api.record", fail)
    assert_error(client.post("/academic/prototype", json=payload), 500, ["academic_processing_failed"])
    events = [event for event in caplog.records if event.name == "app.academic_api"]
    assert len(events) == 1
    assert events[0].getMessage() == "Academic processing failed"
    assert not events[0].exc_info
    assert INTERNAL_MARKER not in caplog.text and PAYLOAD_MARKER not in caplog.text


def test_router_errors_preserve_existing_http_baseline(client: TestClient) -> None:
    client.post("/academic/prototype", content="{")
    for method, path, code, body in [
        ("GET", "/health", 200, {"status": "ok"}),
        ("GET", "/__baseline_missing__", 404, {"detail": "Not Found"}),
        ("POST", "/health", 405, {"detail": "Method Not Allowed"}),
    ]:
        response = client.request(method, path)
        assert response.status_code == code and response.json() == body
        assert response.headers["content-type"] == "application/json"
        if code == 405:
            assert response.headers["allow"] == "GET"


def test_openapi_documents_academic_raw_snapshot_not_operational_contract(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    assert "/academic/prototype" in schema["paths"]
    operation = schema["paths"]["/academic/prototype"]["post"]
    body = operation["requestBody"]["content"]["application/json"]["schema"]
    assert body["required"] == ["products", "orders", "distributions"]
    assert body["properties"]["products"]["items"]["required"] == ["id", "name", "category"]
    assert {"200", "422", "500"} <= set(operation["responses"])
