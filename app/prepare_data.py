"""Validate authorized synthetic snapshots without changing or storing input values."""

import argparse
import json
import sys
from uuid import UUID

FIELDS = {
    "products": ("id", "name", "category"),
    "orders": ("id", "product_id", "quantity"),
    "distributions": ("id", "order_id", "status"),
}


def uuid_key(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    try:
        return str(UUID(value))
    except ValueError:
        return None


def validate(batch: object) -> list[str]:
    if not isinstance(batch, dict) or set(batch) != set(FIELDS):
        return ["input: expected products,orders,distributions arrays"]
    errors: list[str] = []
    identities: dict[str, set[str]] = {table: set() for table in FIELDS}
    references: list[tuple[str, str, str]] = []
    for table, fields in FIELDS.items():
        rows = batch[table]
        if not isinstance(rows, list):
            errors.append(f"{table}: expected array")
            continue
        for index, row in enumerate(rows):
            path = f"{table}[{index}]"
            if not isinstance(row, dict):
                errors.append(f"{path}: expected fields {','.join(sorted(fields))}")
                continue
            identity = uuid_key(row.get("id"))
            if set(row) != set(fields):
                errors.append(f"{path}: expected fields {','.join(sorted(fields))}")
                if identity is not None:
                    identities[table].add(identity)
                continue
            for field in fields:
                value = row[field]
                location = f"{path}.{field}"
                if field == "id" or field.endswith("_id"):
                    key = uuid_key(value)
                    if key is None:
                        errors.append(f"{location}: expected UUID string")
                    elif field == "id":
                        if key in identities[table]:
                            errors.append(f"{location}: duplicate primary key")
                        identities[table].add(key)
                    else:
                        target = "products" if field == "product_id" else "orders"
                        references.append((location, key, target))
                elif field in ("name", "category"):
                    limit = 160 if field == "name" else 80
                    if not isinstance(value, str) or not value.strip(" ") or len(value) > limit:
                        errors.append(
                            f"{location}: expected nonblank text of at most {limit} characters"
                        )
                elif field == "quantity":
                    if type(value) is not int or not 1 <= value <= 2147483647:
                        errors.append(f"{location}: expected integer between 1 and 2147483647")
                elif value not in ("pending", "in_transit", "delivered"):
                    errors.append(f"{location}: expected pending, in_transit or delivered")
    for location, key, target in references:
        if key not in identities[target]:
            errors.append(f"{location}: reference missing from {target}")
    return errors


def emit(payload: object, *, error: bool = False) -> None:
    print(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False),
        file=sys.stderr if error else sys.stdout,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a complete synthetic snapshot from stdin; never modify input.",
        epilog=("Success: prepared JSON on stdout, exit 0. Invalid batch: errors on stderr, "
                "empty stdout, exit 1. No imputation, business deduplication or demand inference."),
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
    emit({"prepared": batch, "transformations": [], "excluded": []})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
