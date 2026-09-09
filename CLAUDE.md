# CLAUDE.md

## Project

**hummbl-framework-crosswalks** - Governed corpus of external-framework-to-HUMMBL primitive crosswalks.

## Commands

`ash
# Validate repository
python scripts/validate_repository.py
`

## Architecture

- rameworks/ - crosswalk outputs per external framework
- scripts/ - validation tooling
- docs/ - documentation
- hummbl.repo.yaml - repo manifest

## Key Conventions

- Preserve source authority and framework version
- Distinguish source text from HUMMBL mapping
- Record mapping rationale, gaps, and conflicts
- Emit receipts for durable crosswalk rows
- Conventional Commits
- AI agents may assist but must not be credited in commit metadata
