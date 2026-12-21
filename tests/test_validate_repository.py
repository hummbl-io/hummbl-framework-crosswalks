"""Regression checks for the crosswalk corpus ingress boundary."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import validate_repository as validator


ROW = {
    "row_id": "example-row-1",
    "source_ref": "example:control-1",
    "source_text_summary": "A source statement.",
    "hummbl_primitive": "receipt",
    "mapping_type": "partial",
    "rationale": "A candidate mapping rationale.",
    "confidence": 0.7,
    "receipt_id": "example-receipt-1",
}


class CrosswalkIngressTests(unittest.TestCase):
    def test_existing_candidate_corpus_remains_valid(self) -> None:
        self.assertEqual(validator.check_jsonl(), [])

    def test_agent_authorization_receipt_coverage(self):
        path = validator.ROOT / "frameworks" / "agent-authorization" / "v0.1" / "crosswalk.jsonl"
        failures, reports = validator.inspect_jsonl()
        self.assertEqual(failures, [])
        self.assertEqual(reports[path].issues, [])
        self.assertEqual(reports[path].linked, 10)

    def test_existing_candidate_mapping_terms_are_not_restricted(self) -> None:
        for mapping_type in ("strong", "exact", "hypothesis"):
            with self.subTest(mapping_type=mapping_type):
                self.assertEqual(
                    validator.check_crosswalk_row({**ROW, "mapping_type": mapping_type}, "example:1"),
                    [],
                )

    def test_rejects_research_packet_fields_even_on_row_shaped_object(self) -> None:
        for field in validator.RESEARCH_PACKET_FIELDS:
            with self.subTest(field=field):
                packet = {**ROW, field: "research_only_unadmitted"}
                failures = validator.check_crosswalk_row(packet, "example:1")
                self.assertEqual(len(failures), 1)
                self.assertIn(field, failures[0])

    def test_rejects_missing_row_fields_and_non_object(self) -> None:
        for field in validator.CROSSWALK_ROW_FIELDS:
            with self.subTest(field=field):
                incomplete = {key: value for key, value in ROW.items() if key != field}
                failures = validator.check_crosswalk_row(incomplete, "example:1")
                self.assertEqual(len(failures), 1)
                self.assertIn(field, failures[0])
        self.assertIn("expected JSON object", validator.check_crosswalk_row([], "example:1")[0])

    def test_guard_applies_only_to_framework_crosswalk_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            rows = root / "frameworks" / "example" / "v0.1" / "crosswalk.jsonl"
            rows.parent.mkdir(parents=True)
            rows.write_text(
                json.dumps({"record_kind": "candidate_language_resource_observation_v0_1"}) + "\n",
                encoding="utf-8",
            )
            unrelated = root / "_receipts" / "bootstrap.jsonl"
            unrelated.parent.mkdir()
            unrelated.write_text(json.dumps({"record_kind": "unrelated"}) + "\n", encoding="utf-8")
            with patch.object(validator, "ROOT", root):
                failures = validator.check_jsonl()
        self.assertEqual(len(failures), 1)
        self.assertIn("frameworks/example/v0.1/crosswalk.jsonl:1", failures[0])
        self.assertIn("research packet", failures[0])


class ReceiptLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(patch.object(validator, "ROOT", self.root))
        self.enterContext(patch.object(validator, "REQUIRED", []))
        self.rows = self.root / "frameworks" / "example" / "v0.1" / "crosswalk.jsonl"
        self.rows.parent.mkdir(parents=True)
        self.receipts = self.root / "_receipts" / "example.jsonl"
        self.receipts.parent.mkdir()
        self.receipt = {
            "receipt_id": ROW["receipt_id"], "framework": "example", "version": "v0.1",
            "row_count": 1, "validation_status": "pending",
        }
        self.write(self.rows, ROW)

    @staticmethod
    def write(path: Path, *items: dict) -> None:
        path.write_text("".join(json.dumps(item) + "\n" for item in items), encoding="utf-8")

    def run_validator(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = validator.main(list(args))
        return code, output.getvalue()

    def test_missing_receipt_warns_or_fails_without_printing_row_values(self):
        self.write(self.root / "unrelated.jsonl", self.receipt)
        for args, expected, level in [((), 0, "WARN"), (("--require-receipt-links",), 1, "FAIL")]:
            with self.subTest(args=args):
                code, output = self.run_validator(*args)
                self.assertEqual(code, expected)
                self.assertIn(f"{level} frameworks/example/v0.1/crosswalk.jsonl:1", output)
                self.assertIn("missing receipt", output)
                self.assertNotIn(ROW["receipt_id"], output)
                self.assertNotIn(ROW["source_text_summary"], output)

    def test_shared_pending_receipt_reports_rows_without_changing_status(self):
        self.write(self.rows, ROW, {**ROW, "row_id": "another"})
        self.write(self.receipts, {**self.receipt, "row_count": 2})
        before = self.receipts.read_bytes()
        code, output = self.run_validator("--require-receipt-links")
        self.assertEqual(code, 0)
        self.assertIn("2/2 rows linked", output)
        self.assertIn("validation_status=pending: 2", output)
        self.assertEqual(self.receipts.read_bytes(), before)

    def test_inconsistent_receipts_do_not_count(self):
        for changes in ({"framework": "other"}, {"version": "v0.2"}, {"row_count": 2}, {"row_count": True}):
            with self.subTest(changes=changes):
                self.write(self.receipts, {**self.receipt, **changes})
                code, output = self.run_validator("--require-receipt-links")
                self.assertEqual(code, 1)
                self.assertIn("0/1 rows linked", output)
                self.assertIn("mismatch", output)

    def test_duplicate_receipt_ids_across_files_are_ambiguous(self):
        self.write(self.receipts, self.receipt)
        self.write(self.receipts.with_name("other.jsonl"), self.receipt)
        code, output = self.run_validator("--require-receipt-links")
        self.assertEqual(code, 1)
        self.assertIn("ambiguous receipt ID", output)

    def test_duplicate_json_keys_are_rejected_before_reporting_coverage(self):
        self.receipts.write_text(
            '{"receipt_id":"first","receipt_id":"second"}\n', encoding="utf-8"
        )
        code, output = self.run_validator()
        self.assertEqual(code, 1)
        self.assertIn("duplicate object key", output)
        self.assertNotIn("rows linked", output)

    def test_invalid_or_duplicate_row_identifiers_fail_bootstrap(self):
        for field in ("row_id", "receipt_id"):
            for value in ("  ", None, []):
                with self.subTest(field=field, value=value):
                    self.write(self.rows, {**ROW, field: value})
                    self.assertEqual(self.run_validator()[0], 1)
        self.write(self.rows, ROW, ROW)
        code, output = self.run_validator()
        self.assertEqual(code, 1)
        self.assertIn("duplicate row_id", output)

    def test_empty_or_absent_corpus_cannot_satisfy_required_links(self):
        self.write(self.rows)
        self.assertEqual(self.run_validator("--require-receipt-links")[0], 1)
        self.rows.unlink()
        self.assertEqual(self.run_validator("--require-receipt-links")[0], 1)

    def test_external_symlink_is_not_a_receipt(self):
        external = self.root / "other.json"
        self.write(external, self.receipt)
        try:
            self.receipts.symlink_to(external)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        code, output = self.run_validator()
        self.assertEqual(code, 1)
        self.assertIn("expected regular JSONL file", output)
        self.assertNotIn("rows linked", output)


if __name__ == "__main__":
    unittest.main()
