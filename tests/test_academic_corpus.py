import json
import subprocess
import sys
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def test_versioned_corpus_reproduces_complete_actual_report_twice() -> None:
    source = FIXTURES / "academic-evaluation.json"
    reference = FIXTURES / "academic-evaluation-report.json"
    before, expected = source.read_bytes(), reference.read_bytes()
    manifest, report = json.loads(before), json.loads(expected)
    assert [case["id"] for case in manifest["cases"]] == [
        "original", "p2", "tie", "empty", "invalid",
    ]
    assert report["status"] == "passed"
    assert report["metrics"] == {
        "prototype_exact": 4, "baseline_exact": 4, "rejection_exact": 1, "repeatability": 5,
    }
    assert report["configuration"] == manifest["configuration"]
    for case, result in zip(manifest["cases"], report["cases"], strict=True):
        assert result["input"] == case["input"] and result["expect"] == case["expect"]
        assert len(result["runs"]) == 2 and result["repeatable"]
    for _ in range(2):
        with source.open() as stream:
            result = subprocess.run(
                [sys.executable, "-m", "app.evaluate_academic"],
                stdin=stream, capture_output=True, text=True, check=False, timeout=30,
            )
        assert (result.returncode, result.stdout, result.stderr) == (0, expected.decode(), "")
        assert source.read_bytes() == before and reference.read_bytes() == expected
