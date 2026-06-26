# Agent Instructions

This repo stores governed framework crosswalk outputs.

Agents must:

- preserve source authority and framework version;
- distinguish source text from HUMMBL mapping;
- record mapping rationale;
- record gaps, conflicts, and non-mappings;
- emit receipts for durable crosswalk rows;
- avoid storing secrets or private reasoning traces;
- avoid claiming compliance certification.

Working pattern:

1. Identify framework and version.
2. Record source authority.
3. Add crosswalk rows.
4. Record rationale, gaps, and conflicts.
5. Emit receipt.
6. Validate before promotion.
