#!/usr/bin/env python3
"""Stdlib-only repository and crosswalk packet boundary validator."""

from __future__ import annotations

import json
import sys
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
# They are present in both corpus fixtures; this is not a promotion or receipt gate.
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
    return []


def check_jsonl() -> list[str]:
    failures: list[str] = []
    for path in sorted(ROOT.rglob("*.jsonl")):
        if ".git" in path.parts:
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                failures.append(f"invalid JSONL: {rel(path)}:{lineno}: {exc}")
                continue
            if is_crosswalk_rows_file(path):
                failures.extend(check_crosswalk_row(value, f"{rel(path)}:{lineno}"))
    return failures


def main() -> int:
    failures = [*check_required(), *check_jsonl()]
    if failures:
        for failure in failures:
            print(f"FAIL {failure}", file=sys.stderr)
        return 1
    print("repository bootstrap validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
