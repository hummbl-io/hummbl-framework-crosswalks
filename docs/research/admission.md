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

The repository validator now checks JSONL syntax and, for `frameworks/**/crosswalk.jsonl`, requires the existing row fields while rejecting research-packet discriminators. Passing it is a shape check only. It does not validate source authority, mapping semantics, receipt resolution, or promotion, and it does not reconcile this corpus's mapping terms with the Crosswalk Engine schema.

## Promotion rule

Crosswalks may become reference artifacts only after source authority, mapping rationale, gap/conflict handling, and receipt validation pass.

## Retirement rule

If crosswalk outputs become stale or superseded, archive under a dated version path with a supersession receipt.
