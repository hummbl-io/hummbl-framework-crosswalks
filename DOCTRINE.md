# DOCTRINE.md - hummbl-framework-crosswalks

**Status:** v0.1
**Steward:** HUMMBL Research Institute

## 1. Thesis

This repo stores governed crosswalk outputs mapping external frameworks (NIST AI RMF, OWASP, ISO 42001, EU AI Act, SOC 2) to HUMMBL primitives. The core bet is that framework-to-primitive mappings should be transparent, versioned, and receipt-bearing rather than implicit claims.

## 2. Conceptual vocabulary

- **Crosswalk** - mapping from an external framework's controls to HUMMBL primitives
- **Source authority** - the canonical version of the external framework being mapped
- **Non-mapping** - explicit record of where HUMMBL primitives do not map to a framework control

## 3. Design principles

1. **Distinguish source text from HUMMBL mapping.** Never blend the two.
2. **Record gaps and conflicts.** Non-mappings are as valuable as mappings.
3. **Emit receipts.** Every durable crosswalk row gets a KRINEIA receipt.

## 4. Boundaries

This repo is not a compliance certification, a secrets store, or a substitute for legal advice.

## 5. Open questions

- How should crosswalks handle framework version transitions?
- Should crosswalks be machine-readable (JSON/YAML) or human-readable (Markdown)?
