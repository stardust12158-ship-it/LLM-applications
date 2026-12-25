"""Check whether a reviewer receipt covers the current revision constraints."""

import argparse
import json
from pathlib import Path
import sys


def index_rows(data, key, fields, statuses):
    if not isinstance(data, dict) or not isinstance(data.get(key), list):
        raise ValueError(f"{key} must be a JSON array")

    indexed = {}
    for row in data[key]:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(field), str) or not row[field].strip()
            for field in fields
        ):
            raise ValueError(f"each {key} row must include {', '.join(fields)}")
        item_id = row["id"]
        if item_id in indexed:
            raise ValueError(f"duplicate {key} ID: {item_id}")
        if row["status"] not in statuses:
            raise ValueError(f"invalid {key} status for {item_id}: {row['status']}")
        indexed[item_id] = row
    return indexed


def is_revision_scope(scope):
    return scope in {"outline", "final"} or (
        scope.startswith("section:") and bool(scope.removeprefix("section:").strip())
    )


def check(ledger, receipt, scope, version):
    if not is_revision_scope(scope):
        raise ValueError(f"invalid revision scope: {scope}")
    constraints = index_rows(
        ledger, "constraints",
        ("id", "scope", "status", "requirement", "decision"),
        {"active", "withdrawn"},
    )
    for item_id, row in constraints.items():
        if row["scope"] != "all" and not is_revision_scope(row["scope"]):
            raise ValueError(f"invalid constraint scope for {item_id}: {row['scope']}")
    checks = index_rows(receipt, "checks", ("id", "status"), {"kept", "missing", "unverified"})
    if receipt.get("version") != version:
        raise ValueError(f"receipt version must match {version}")
    active = {
        item_id for item_id, row in constraints.items()
        if row["status"] == "active" and row["scope"] in {scope, "all"}
    }

    for item_id in sorted(checks.keys() - active):
        yield f"{item_id}: unexpected ID for {scope}"
    for item_id in sorted(active):
        row = checks.get(item_id)
        if row is None:
            yield f"{item_id}: missing receipt item"
            continue
        if row["status"] != "kept":
            yield f"{item_id}: {row['status']}"
            continue
        location = row.get("location")
        if not isinstance(location, str) or not location.strip():
            yield f"{item_id}: kept without a location"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("scope")
    parser.add_argument("version")
    args = parser.parse_args()

    try:
        with args.ledger.open(encoding="utf-8-sig") as stream:
            ledger = json.load(stream)
        receipt = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        issues = list(check(ledger, receipt, args.scope, args.version))
    except (OSError, ValueError) as error:
        print(f"Invalid revision data: {error}", file=sys.stderr)
        return 2

    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    print(f"Revision receipt passed: {args.scope} / {args.version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
