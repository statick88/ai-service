import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def invoke(tmp_path: Path, source: str) -> subprocess.CompletedProcess[str]:
    path = tmp_path / "input.json"
    path.write_text(source)
    before = path.read_bytes()
    with path.open() as stream:
        result = subprocess.run(
            [sys.executable, "-m", "app.prepare_data"],
            stdin=stream, capture_output=True, text=True, check=False, timeout=10,
        )
    assert path.read_bytes() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["input.json"]
    return result


def test_valid_batch_is_reproducible_and_keeps_business_duplicates(tmp_path: Path) -> None:
    source = (FIXTURES / "prepare-valid.json").read_text()
    expected = json.dumps(
        {"prepared": json.loads(source), "transformations": [], "excluded": []},
        sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ) + "\n"
    for _ in range(2):
        result = invoke(tmp_path, source)
        assert (result.returncode, result.stdout, result.stderr) == (0, expected, "")


def test_invalid_batch_reports_all_errors_without_partial_output(tmp_path: Path) -> None:
    result = invoke(tmp_path, (FIXTURES / "prepare-invalid.json").read_text())
    errors = [
        "products[0].name: expected nonblank text of at most 160 characters",
        "orders[0].quantity: expected integer between 1 and 2147483647",
    ]
    assert (result.returncode, result.stdout, result.stderr) == (
        1, "", json.dumps({"errors": errors}, sort_keys=True, separators=(",", ":")) + "\n",
    )


@pytest.mark.parametrize(
    ("table", "field", "value", "message"),
    [
        ("products", "id", "bad", "expected UUID string"),
        ("products", "name", None, "expected nonblank text of at most 160 characters"),
        ("products", "name", "x" * 161, "expected nonblank text of at most 160 characters"),
        ("products", "category", " ", "expected nonblank text of at most 80 characters"),
        ("products", "category", "x" * 81, "expected nonblank text of at most 80 characters"),
        ("orders", "id", None, "expected UUID string"),
        ("orders", "quantity", True, "expected integer between 1 and 2147483647"),
        ("orders", "quantity", 2147483648, "expected integer between 1 and 2147483647"),
        ("orders", "quantity", 1.5, "expected integer between 1 and 2147483647"),
        ("orders", "product_id", None, "expected UUID string"),
        ("orders", "product_id", "00000000-0000-4000-8000-000000000099", "reference missing from products"),
        ("distributions", "id", "bad", "expected UUID string"),
        ("distributions", "order_id", "00000000-0000-4000-8000-000000000099", "reference missing from orders"),
        ("distributions", "status", "unknown", "expected pending, in_transit or delivered"),
    ],
)
def test_structural_rejection(
    tmp_path: Path, table: str, field: str, value: object, message: str,
) -> None:
    batch = json.loads((FIXTURES / "prepare-valid.json").read_text())
    batch[table][0][field] = value
    result = invoke(tmp_path, json.dumps(batch))
    errors = [f"{table}[0].{field}: {message}"]
    if field == "id" and table in ("products", "orders"):
        errors.append(
            "orders[0].product_id: reference missing from products" if table == "products"
            else "distributions[0].order_id: reference missing from orders"
        )
    expected = {"errors": errors}
    assert (result.returncode, result.stdout, result.stderr) == (
        1, "", json.dumps(expected, sort_keys=True, separators=(",", ":")) + "\n",
    )


def test_missing_field_and_primary_key_collision_reject_whole_batch(tmp_path: Path) -> None:
    batch = json.loads((FIXTURES / "prepare-valid.json").read_text())
    del batch["products"][0]["name"]
    batch["products"].append(copy.deepcopy(batch["products"][1]))
    result = invoke(tmp_path, json.dumps(batch))
    expected = {"errors": [
        "products[0]: expected fields category,id,name",
        "products[2].id: duplicate primary key",
    ]}
    assert (result.returncode, result.stdout, result.stderr) == (
        1, "", json.dumps(expected, sort_keys=True, separators=(",", ":")) + "\n",
    )


@pytest.mark.parametrize("status", ["pending", "in_transit", "delivered"])
def test_valid_boundaries_do_not_transform_values(tmp_path: Path, status: str) -> None:
    batch = json.loads((FIXTURES / "prepare-valid.json").read_text())
    batch["products"][0].update(name="x" * 160, category="x" * 80)
    batch["orders"][0]["quantity"] = 2147483647
    batch["distributions"][0]["status"] = status
    result = invoke(tmp_path, json.dumps(batch))
    expected = {"prepared": batch, "transformations": [], "excluded": []}
    assert (result.returncode, result.stdout, result.stderr) == (
        0, json.dumps(expected, sort_keys=True, separators=(",", ":")) + "\n", "",
    )


@pytest.mark.parametrize(
    ("source", "error"),
    [
        ("{", "input: expected valid JSON"),
        ("[]", "input: expected products,orders,distributions arrays"),
        ('{"products":[],"orders":[],"distributions":null}', "distributions: expected array"),
        ('{"products":[null],"orders":[],"distributions":[]}', "products[0]: expected fields category,id,name"),
    ],
)
def test_malformed_envelope_is_atomic(tmp_path: Path, source: str, error: str) -> None:
    result = invoke(tmp_path, source)
    assert (result.returncode, result.stdout, result.stderr) == (
        1, "", json.dumps({"errors": [error]}, sort_keys=True, separators=(",", ":")) + "\n",
    )
