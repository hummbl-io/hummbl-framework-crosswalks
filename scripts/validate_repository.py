#!/usr/bin/env python3
"""Validate candidate crosswalk structure and report local receipt links."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = [
    "README.md",
    "CONSTITUTION.md",
    "AGENTS.md",
    "hummbl.repo.yaml",
    "docs/research/admission.md",
    "docs/architecture/consolidation-plan.md",
    "_receipts/bootstrap.jsonl",
]

# These fields distinguish a crosswalk mapping row from a research observation.
# They are present in both corpus fixtures. Promotion is a separate decision.
CROSSWALK_ROW_FIELDS = frozenset(
    {
        "row_id",
        "source_ref",
        "source_text_summary",
        "hummbl_primitive",
        "mapping_type",
        "rationale",
        "confidence",
        "receipt_id",
    }
)
RESEARCH_PACKET_FIELDS = frozenset(
    {
        "record_kind",
        "payload_kind",
        "admission_state",
        "referent",
        "capability",
        "catalog_observation",
        "source_observation",
    }
)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def check_required() -> list[str]:
    return [f"missing required file: {p}" for p in REQUIRED if not (ROOT / p).is_file()]


def is_crosswalk_rows_file(path: Path) -> bool:
    parts = path.relative_to(ROOT).parts
    return len(parts) >= 3 and parts[0] == "frameworks" and parts[-1] == "crosswalk.jsonl"


def check_crosswalk_row(value: object, location: str) -> list[str]:
    if not isinstance(value, dict):
        return [f"invalid crosswalk row: {location}: expected JSON object"]
    forbidden = sorted(RESEARCH_PACKET_FIELDS.intersection(value))
    if forbidden:
        return [f"research packet in crosswalk rows: {location}: {', '.join(forbidden)}"]
    missing = sorted(CROSSWALK_ROW_FIELDS.difference(value))
    if missing:
        return [f"incomplete crosswalk row: {location}: missing {', '.join(missing)}"]
    for name in ("row_id", "receipt_id"):
        if not isinstance(value[name], str) or not value[name].strip():
            return [f"invalid crosswalk row: {location}: expected nonempty {name}"]
    return []


@dataclass
class ReceiptReport:
    rows: int
    linked: int = 0
    pending: int = 0
    issues: list[str] = field(default_factory=list)


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject repeated keys before the JSON decoder discards earlier values."""
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate object key")
    return obj


def check_receipt_links(
    path: Path, references: dict[str, list[int]], receipts: dict[str, list[dict]]
) -> ReceiptReport:
    """Check local identifiers and scope without assigning a validation verdict."""
    report = ReceiptReport(rows=sum(map(len, references.values())))
    if not report.rows:
        report.issues.append(f"{rel(path)}: no mapping rows")
        return report
    if len(path.relative_to(ROOT).parts) != 4:
        report.issues.append(f"{rel(path)}: expected framework and version directories")
        return report

    framework, version = path.parent.parent.name, path.parent.name
    for receipt_id, lines in references.items():
        location = f"{rel(path)}:{lines[0]} (affected rows: {len(lines)})"
        matches = receipts.get(receipt_id, [])
        if not matches:
            report.issues.append(f"{location}: missing receipt")
            continue
        if len(matches) != 1:
            report.issues.append(f"{location}: ambiguous receipt ID")
            continue
        receipt = matches[0]
        if (receipt.get("framework"), receipt.get("version")) != (framework, version):
            report.issues.append(f"{location}: receipt framework or version mismatch")
            continue
        if "row_count" in receipt:
            count = receipt["row_count"]
            if type(count) is not int or count != len(lines):
                report.issues.append(f"{location}: receipt row count mismatch")
                continue
        report.linked += len(lines)
        if receipt.get("validation_status") == "pending":
            report.pending += len(lines)
    return report


def inspect_jsonl() -> tuple[list[str], dict[Path, ReceiptReport]]:
    failures: list[str] = []
    receipts: dict[str, list[dict]] = defaultdict(list)
    references: dict[Path, dict[str, list[int]]] = {}
    for path in sorted(ROOT.rglob("*.jsonl")):
        parts = path.relative_to(ROOT).parts
        if ".git" in parts:
            continue
        if path.is_symlink() or not path.is_file():
            failures.append(f"expected regular JSONL file: {rel(path)}")
            continue
        crosswalk = is_crosswalk_rows_file(path)
        if crosswalk:
            references[path] = defaultdict(list)
        row_ids: set[str] = set()
        try:
            lines = path.read_text(encoding="utf-8").split("\n")
        except (OSError, UnicodeError):
            failures.append(f"cannot read UTF-8 JSONL: {rel(path)}")
            continue
        for lineno, line in enumerate(lines, 1):
            if not line.strip():
                continue
            location = f"{rel(path)}:{lineno}"
            try:
                value = json.loads(line, object_pairs_hook=unique_object)
            except ValueError as exc:
                failures.append(f"invalid JSONL: {location}: {exc}")
                continue
            if crosswalk:
                errors = check_crosswalk_row(value, location)
                if errors:
                    failures.extend(errors)
                    continue
                if value["row_id"] in row_ids:
                    failures.append(f"duplicate row_id: {location}")
                    continue
                row_ids.add(value["row_id"])
                references[path][value["receipt_id"]].append(lineno)
            elif parts[0] == "_receipts" and isinstance(value, dict):
                receipt_id = value.get("receipt_id")
                if isinstance(receipt_id, str) and receipt_id.strip():
                    receipts[receipt_id].append(value)

    reports = {path: check_receipt_links(path, refs, receipts) for path, refs in references.items()}
    return failures, reports


def check_jsonl() -> list[str]:
    """Preserve the shape-only interface for existing callers."""
    return inspect_jsonl()[0]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-receipt-links", action="store_true",
        help="Fail on missing, ambiguous or inconsistent local links. Does not check approval.",
    )
    args = parser.parse_args(argv)
    failures = check_required()
    errors, reports = inspect_jsonl()
    failures.extend(errors)
    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        return 1

    issues = []
    if not reports:
        issues.append("no crosswalk files found")
    for path, report in reports.items():
        print(
            f"{rel(path)}: {report.linked}/{report.rows} rows linked, "
            f"linked rows with validation_status=pending: {report.pending}"
        )
        issues.extend(report.issues)
    level = "FAIL" if args.require_receipt_links else "WARN"
    for issue in issues:
        print(f"{level} {issue}", file=sys.stderr)
    if issues and args.require_receipt_links:
        return 1
    print("repository bootstrap validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
