"""Evaluate known academic oracles, not ML accuracy or operational validity."""

import argparse
import json
import subprocess
import sys
from typing import Any, cast

from app.prepare_data import emit

CASE_IDS = ("original", "p2", "tie", "empty", "invalid")
GOALS = {"prototype_exact": 4, "baseline_exact": 4, "rejection_exact": 1, "repeatability": 5}
CONFIG_FIELDS = {"design_version", "prototype", "baseline", "tie_break", "validation", "trained"}
RESULT_FIELDS = {"status", "product_id", "order_record_count", "reason"}


def encode(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"


def complete(value: object) -> bool:
    if not isinstance(value, dict) or set(value) != {"version", "configuration", "cases"}:
        return False
    if type(value["version"]) is not int or value["version"] != 1:
        return False
    config, cases = value["configuration"], value["cases"]
    if not isinstance(config, dict) or set(config) != CONFIG_FIELDS:
        return False
    if not isinstance(cases, list) or len(cases) != len(CASE_IDS):
        return False
    for name, case in zip(CASE_IDS, cases):
        if not isinstance(case, dict) or set(case) != {"id", "input", "expect"}:
            return False
        expected = case["expect"]
        if case["id"] != name or not isinstance(expected, dict):
            return False
        code = expected.get("exit_code")
        if type(code) is not int or code != (1 if name == "invalid" else 0):
            return False
        if name == "invalid":
            if set(expected) != {"exit_code", "errors"}:
                return False
            errors = expected["errors"]
            if not isinstance(errors, list) or not errors or not all(isinstance(e, str) for e in errors):
                return False
        else:
            if set(expected) != {"exit_code", "prototype", "baseline"}:
                return False
            for method in ("prototype", "baseline"):
                result = expected[method]
                if not isinstance(result, dict) or set(result) != RESULT_FIELDS:
                    return False
    return True


def stream(value: str | bytes | None) -> str:
    return value.decode("utf-8", errors="replace") if isinstance(value, bytes) else value or ""


def execute(batch: object, timeout: float) -> dict[str, Any]:
    try:
        process = subprocess.run(
            [sys.executable, "-m", "app.academic_prototype"],
            input=encode(batch), capture_output=True, text=True, timeout=timeout, check=False,
        )
        return {"exit_code": process.returncode, "stdout": process.stdout, "stderr": process.stderr}
    except subprocess.TimeoutExpired as error:
        return {
            "exit_code": None, "stdout": stream(error.stdout), "stderr": stream(error.stderr),
            "error": "TimeoutExpired",
        }
    except (OSError, UnicodeError) as error:
        return {"exit_code": None, "stdout": "", "stderr": "", "error": type(error).__name__}


def matches(
    case: dict[str, Any], run: dict[str, Any], config: dict[str, Any],
) -> tuple[bool, bool, bool]:
    expected = case["expect"]
    if "error" in run or run["exit_code"] != expected["exit_code"]:
        return False, False, False
    if expected["exit_code"] == 1:
        rejected = run["stdout"] == "" and run["stderr"] == encode({"errors": expected["errors"]})
        return False, False, rejected
    try:
        record = json.loads(run["stdout"])
    except ValueError:
        return False, False, False
    if not isinstance(record, dict) or set(record) != {"configuration", "input", "prototype", "baseline"}:
        return False, False, False
    header = (
        run["stderr"] == "" and run["stdout"] == encode(record)
        and encode(record["configuration"]) == encode(config)
        and encode(record["input"]) == encode(case["input"])
    )
    return (
        header and encode(record["prototype"]) == encode(expected["prototype"]),
        header and encode(record["baseline"]) == encode(expected["baseline"]),
        False,
    )


def evaluate(manifest: dict[str, Any], timeout: float) -> dict[str, object]:
    metrics = {key: 0 for key in GOALS}
    reports = []
    for case in manifest["cases"]:
        runs = []
        for _ in range(2):
            run = execute(case["input"], timeout)
            runs.append(run)
            if "error" in run or run["exit_code"] != case["expect"]["exit_code"]:
                break  # Never retry an unexpected failure or timeout.
        checks = [matches(case, run, manifest["configuration"]) for run in runs]
        flags = {
            key: len(runs) == 2 and all(check[index] for check in checks)
            for index, key in enumerate(("prototype_exact", "baseline_exact", "rejection_exact"))
        }
        repeatable = (
            len(runs) == 2 and all("error" not in run for run in runs)
            and runs[0] == runs[1] and runs[0]["exit_code"] == case["expect"]["exit_code"]
        )
        for key, passed in flags.items():
            metrics[key] += int(passed)
        metrics["repeatability"] += int(repeatable)
        reports.append({**case, "runs": runs, **flags, "repeatable": repeatable})
    return {
        "status": "passed" if metrics == GOALS else "failed", "version": manifest["version"],
        "configuration": manifest["configuration"], "metrics": metrics, "cases": reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate five known synthetic oracles from stdin, not ML generalization.",
        epilog="Exit 0 only for total conformity; exit 1 for incomplete/failed evaluation. No retries.",
    )
    parser.add_argument("--timeout", type=float, default=10, help="seconds per fixed child CLI (0 < n <= 10)")
    args = parser.parse_args()
    try:
        value: object = json.load(sys.stdin)
    except (ValueError, UnicodeError):
        value = None
    if not complete(value) or not 0 < args.timeout <= 10:
        emit({"errors": ["invalid_manifest"]}, error=True)
        return 1
    report = evaluate(cast(dict[str, Any], value), args.timeout)
    emit(report)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
