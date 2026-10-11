"""Regression checks for the crosswalk corpus ingress boundary."""

from __future__ import annotations

import json
import tempfile
import unittest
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


if __name__ == "__main__":
    unittest.main()
