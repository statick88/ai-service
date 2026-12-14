import copy
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
CONFIG = json.loads((FIXTURES / "academic-reference.json").read_text())["configuration"]
METRICS = {"prototype_exact": 4, "baseline_exact": 4, "rejection_exact": 1, "repeatability": 5}


def encode(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"


def corpus() -> dict[str, Any]:
    original = json.loads((FIXTURES / "prepare-valid.json").read_text())
    p1, p2 = [row["id"] for row in original["products"]]
    cases = []
    for name, winner, count, baseline_count in [
        ("original", p1, 1, 1), ("p2", p2, 1, 0), ("tie", p1, 1, 1), ("empty", None, None, None),
    ]:
        batch = copy.deepcopy(original)
        if name == "p2":
            batch["orders"][0]["product_id"] = p2
        if name == "tie":
            batch["orders"].append({
                "id": "00000000-0000-4000-8000-000000000005", "product_id": p2, "quantity": 1,
            })
        if name == "empty":
            batch["orders"], batch["distributions"] = [], []
        expected = {}
        for method, product, amount, reason in [
            ("prototype", winner, count, "highest_synthetic_order_record_count"),
            ("baseline", p1 if winner else None, baseline_count, "smallest_synthetic_product_uuid"),
        ]:
            expected[method] = {
                "status": "candidate" if winner else "abstain",
                "product_id": product, "order_record_count": amount,
                "reason": reason if winner else "no_order_records",
            }
        cases.append({"id": name, "input": batch, "expect": {"exit_code": 0, **expected}})
    cases.append({
        "id": "invalid", "input": json.loads((FIXTURES / "prepare-invalid.json").read_text()),
        "expect": {"exit_code": 1, "errors": [
            "products[0].name: expected nonblank text of at most 160 characters",
            "orders[0].quantity: expected integer between 1 and 2147483647",
        ]},
    })
    return {"version": 1, "configuration": CONFIG, "cases": cases}


def invoke(tmp_path: Path, value: object, *options: str) -> subprocess.CompletedProcess[str]:
    path = tmp_path / "corpus.json"
    path.write_text(encode(value))
    before = path.read_bytes()
    with path.open() as stream:
        result = subprocess.run(
            [sys.executable, "-m", "app.evaluate_academic", *options],
            stdin=stream, capture_output=True, text=True, check=False, timeout=30,
        )
    assert path.read_bytes() == before
    assert [p.name for p in tmp_path.iterdir()] == ["corpus.json"]
    return result


def test_complete_corpus_matches_exact_report_twice(tmp_path: Path) -> None:
    manifest = corpus()
    expected_cases = []
    for case in manifest["cases"]:
        exp = case["expect"]
        child = {
            "configuration": CONFIG, "input": case["input"],
            **{k: exp[k] for k in ("prototype", "baseline") if k in exp},
        }
        invalid = case["id"] == "invalid"
        run = {
            "exit_code": exp["exit_code"], "stdout": "" if invalid else encode(child),
            "stderr": encode({"errors": exp["errors"]}) if invalid else "",
        }
        expected_cases.append({
            **case, "runs": [run, run], "prototype_exact": not invalid,
            "baseline_exact": not invalid, "rejection_exact": invalid, "repeatable": True,
        })
    expected = {
        "status": "passed", "version": 1, "configuration": CONFIG,
        "metrics": METRICS, "cases": expected_cases,
    }
    for _ in range(2):
        result = invoke(tmp_path, manifest)
        assert (result.returncode, result.stdout, result.stderr) == (0, encode(expected), "")


@pytest.mark.parametrize("failure", ["oracle", "incomplete", "unexecuted", "timeout"])
def test_failed_or_incomplete_execution_is_not_success(tmp_path: Path, failure: str) -> None:
    manifest = corpus()
    options: tuple[str, ...] = ()
    if failure == "oracle":
        manifest["cases"][0]["expect"]["prototype"]["order_record_count"] = 99
    elif failure == "incomplete":
        del manifest["cases"][0]["expect"]["baseline"]
    elif failure == "unexecuted":
        manifest["cases"][0]["input"] = manifest["cases"][-1]["input"]
    else:
        options = ("--timeout", "0.000000001")
    result = invoke(tmp_path, manifest, *options)
    assert result.returncode == 1
    if failure == "incomplete":
        assert (result.stdout, result.stderr) == ("", '{"errors":["invalid_manifest"]}\n')
        return
    assert result.stderr == ""
    report = json.loads(result.stdout)
    assert result.stdout == encode(report)
    assert report["status"] == "failed" and len(report["cases"]) == 5
    if failure == "oracle":
        assert report["metrics"] == {**METRICS, "prototype_exact": 3}
    elif failure == "unexecuted":
        assert report["metrics"] == {
            "prototype_exact": 3, "baseline_exact": 3, "rejection_exact": 1, "repeatability": 4,
        }
        assert len(report["cases"][0]["runs"]) == 1
    else:
        assert report["metrics"] == {key: 0 for key in METRICS}
        assert all(len(case["runs"]) == 1 for case in report["cases"])
        assert all(case["runs"][0]["error"] == "TimeoutExpired" for case in report["cases"])
