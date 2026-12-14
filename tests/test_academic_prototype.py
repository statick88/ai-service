import json
import subprocess
import sys
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
P1 = "00000000-0000-4000-8000-000000000001"
P2 = "00000000-0000-4000-8000-000000000002"
CONFIGURATION = {
    "design_version": "academic-count-v1",
    "prototype": "highest_synthetic_order_record_count",
    "baseline": "smallest_synthetic_product_uuid",
    "tie_break": "canonical_uuid_ascending",
    "validation": "synthetic-snapshot-v1",
    "trained": False,
}


def invoke(tmp_path: Path, source: str) -> subprocess.CompletedProcess[str]:
    path = tmp_path / "input.json"
    path.write_text(source)
    before = path.read_bytes()
    with path.open() as stream:
        result = subprocess.run(
            [sys.executable, "-m", "app.academic_prototype"],
            stdin=stream, capture_output=True, text=True, check=False, timeout=10,
        )
    assert path.read_bytes() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["input.json"]
    return result


def candidate(product: str | None, count: int | None, reason: str) -> dict[str, object]:
    return {
        "status": "abstain" if product is None else "candidate",
        "product_id": product, "order_record_count": count, "reason": reason,
    }


@pytest.mark.parametrize("case", ["original", "p2", "tie", "empty", "quantity", "canonical"])
def test_design_oracles_and_complete_record_are_reproducible(tmp_path: Path, case: str) -> None:
    batch = json.loads((FIXTURES / "prepare-valid.json").read_text())
    winner, count, baseline, baseline_count = P1, 1, P1, 1
    if case == "p2":
        batch["orders"][0]["product_id"] = P2
        winner, baseline_count = P2, 0
    elif case in ("tie", "quantity", "canonical"):
        batch["orders"].append({
            "id": "00000000-0000-4000-8000-000000000005", "product_id": P2, "quantity": 1,
        })
        if case == "quantity":
            batch["orders"][0]["quantity"] = 2147483647
            batch["orders"].append({
                "id": "00000000-0000-4000-8000-000000000006", "product_id": P2, "quantity": 1,
            })
            winner, count = P2, 2
        elif case == "canonical":
            high = "FFFFFFFF-FFFF-4FFF-8FFF-FFFFFFFFFFFF"
            low = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
            batch["products"][0]["id"], batch["products"][1]["id"] = high, low
            batch["orders"][0]["product_id"] = high.lower()
            batch["orders"][1]["product_id"] = low.upper()
            winner, baseline = low, low
    elif case == "empty":
        batch["orders"], batch["distributions"] = [], []
    if case == "empty":
        prototype = baseline_result = candidate(None, None, "no_order_records")
    else:
        prototype = candidate(winner, count, str(CONFIGURATION["prototype"]))
        baseline_result = candidate(baseline, baseline_count, str(CONFIGURATION["baseline"]))
    expected = {
        "configuration": CONFIGURATION, "input": batch,
        "prototype": prototype, "baseline": baseline_result,
    }
    stdout = json.dumps(expected, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    for _ in range(2):
        result = invoke(tmp_path, json.dumps(batch))
        assert (result.returncode, result.stdout, result.stderr) == (0, stdout, "")


def test_invalid_fixture_rejects_both_methods_without_success_record(tmp_path: Path) -> None:
    source = (FIXTURES / "prepare-invalid.json").read_text()
    errors = {"errors": [
        "products[0].name: expected nonblank text of at most 160 characters",
        "orders[0].quantity: expected integer between 1 and 2147483647",
    ]}
    result = invoke(tmp_path, source)
    assert (result.returncode, result.stdout, result.stderr) == (
        1, "", json.dumps(errors, sort_keys=True, separators=(",", ":")) + "\n",
    )


def test_reference_record_is_output_of_actual_public_execution(tmp_path: Path) -> None:
    result = invoke(tmp_path, (FIXTURES / "prepare-valid.json").read_text())
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout == (FIXTURES / "academic-reference.json").read_text()


def test_malformed_json_does_not_generate_reference_record(tmp_path: Path) -> None:
    result = invoke(tmp_path, "{")
    assert (result.returncode, result.stdout, result.stderr) == (
        1, "", '{"errors":["input: expected valid JSON"]}\n',
    )
