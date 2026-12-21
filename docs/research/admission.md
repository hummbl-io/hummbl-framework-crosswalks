# Phase -1 Admission Packet

## Repository

`hummbl-io/hummbl-framework-crosswalks`

## Purpose

Admit this repository as the governed corpus for framework-to-HUMMBL primitive crosswalk outputs.

## Core question

Can HUMMBL maintain crosswalk outputs as durable, source-authoritative, receipt-backed artifacts without mixing content corpus with engine implementation?

## Initial gates

- [x] G-ADMISSION-PACKET-PRESENT
- [x] G-AUTHORITY-DECLARED
- [x] G-CONSOLIDATION-PATH-DECLARED
- [x] G-BOOTSTRAP-RECEIPT
- [ ] G-STDLIB-VALIDATOR-PASSES

## Validate a candidate

Run from the repository root with Python 3.11 or newer.

```sh
python scripts/validate_repository.py
python -m unittest discover -s tests -v
```

The [validator](../../scripts/validate_repository.py) checks required files,
JSONL syntax and mapping row structure. It rejects research-packet fields,
blank or non-string IDs on rows, duplicate row IDs within a crosswalk,
repeated JSON keys and symbolic links to JSONL files. Structural failures
stop the report. The default command reports receipt link problems as warnings
so incomplete candidates can still be reviewed.

## Check receipt links

```sh
python scripts/validate_repository.py --require-receipt-links
```

This mode exits with status 1 if a crosswalk is empty, no crosswalks exist,
or a link is missing, ambiguous or inconsistent. An ID must resolve to one
record under `_receipts/`. Its `framework` and `version` must match the directory
names in `frameworks/<framework>/<version>/crosswalk.jsonl`. If the receipt
declares a `row_count`, it must match the number of rows citing it in that file.

Coverage counts rows. Multiple rows may share one receipt. The report counts
linked rows explicitly marked `validation_status=pending` separately. Other
statuses, including an absent status, imply no approval.

The agent-authorization v0.1 crosswalk has ten rows sharing a pending receipt.
The synthetic example v0.0.1 references a receipt absent from this checkout,
so the stricter command currently exits with status 1. Keep that warning
visible until supporting evidence exists.

Neither command verifies source authority, judges mapping semantics, enforces
the Crosswalk Engine vocabulary, or grants promotion or certification.

## Promotion rule

Crosswalks may become reference artifacts only after source authority, mapping rationale, gap/conflict handling, and receipt validation pass.

## Retirement rule

If crosswalk outputs become stale or superseded, archive under a dated version path with a supersession receipt.
