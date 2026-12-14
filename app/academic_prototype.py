"""Run the approved synthetic counting exercise, not a trained model."""

import argparse
import json
import sys
from collections import Counter
from typing import cast

from app.prepare_data import emit, uuid_key, validate

CONFIGURATION = {
    "design_version": "academic-count-v1",
    "prototype": "highest_synthetic_order_record_count",
    "baseline": "smallest_synthetic_product_uuid",
    "tie_break": "canonical_uuid_ascending",
    "validation": "synthetic-snapshot-v1",
    "trained": False,
}


def record(batch: object) -> dict[str, object]:
    # Validation precedes this function; UUID identity is canonical, output IDs are not rewritten.
    rows = cast(dict[str, list[dict[str, object]]], batch)
    products = {
        cast(str, uuid_key(row["id"])): cast(str, row["id"])
        for row in rows["products"]
    }
    counts = Counter(cast(str, uuid_key(row["product_id"])) for row in rows["orders"])

    def result(key: str | None, reason: str) -> dict[str, object]:
        return {
            "status": "abstain" if key is None else "candidate",
            "product_id": None if key is None else products[key],
            "order_record_count": None if key is None else counts[key],
            "reason": reason,
        }

    if not rows["orders"]:
        prototype = baseline = result(None, "no_order_records")
    else:
        prototype = result(
            min(products, key=lambda key: (-counts[key], key)),
            "highest_synthetic_order_record_count",
        )
        baseline = result(min(products), "smallest_synthetic_product_uuid")
    return {
        "configuration": CONFIGURATION, "input": batch,
        "prototype": prototype, "baseline": baseline,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the nontrained academic prototype and UUID baseline on synthetic stdin.",
        epilog=(
            "Valid batch: configuration/input/results JSON on stdout, empty stderr, exit 0. "
            "Invalid batch: errors on stderr, empty stdout, exit 1; no success record. "
            "Input is never modified. No training, real data, API or operational validity."
        ),
    )
    parser.parse_args()
    try:
        batch: object = json.load(sys.stdin)
    except (ValueError, UnicodeError):
        emit({"errors": ["input: expected valid JSON"]}, error=True)
        return 1
    errors = validate(batch)
    if errors:
        emit({"errors": errors}, error=True)
        return 1
    emit(record(batch))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
