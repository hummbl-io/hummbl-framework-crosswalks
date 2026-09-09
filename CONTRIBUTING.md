# Contributing to hummbl-framework-crosswalks

Thank you for considering contributing to hummbl-framework-crosswalks.

Governed corpus of external-framework-to-HUMMBL primitive crosswalks (NIST AI RMF, OWASP, ISO 42001, EU AI Act, SOC 2).

---

## Before You Start

1. **Read the AGENTS.md** for repo-specific agent guidance and constraints.
2. **Open an issue first** for new features, breaking changes, or architectural questions. Bug fixes and documentation improvements do not require an issue.
3. **Check existing issues** - someone may already be working on the same thing.

---

## Development Setup

`ash
git clone https://github.com/hummbl-io/hummbl-framework-crosswalks.git
cd hummbl-framework-crosswalks

# Python projects (where applicable)
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate     # Windows
pip install -e ".[test]"
`

---

## Pull Request Process

1. **Branch naming:** 	ype/description
2. **Commit format:** Conventional Commits - ix:, eat:, docs:, 	est:, efactor
3. **PR description:** Include what changed and why, test plan, and any breaking changes.
4. **CI must pass** before merge.
5. **One concern per PR** - do not bundle unrelated changes.
6. **AI agents may assist** but must not be credited in Git commit authorship metadata or commit-message trailers.

---

## Code Standards

- Python 3.11+ where applicable
- Type hints required for public functions
- No print() statements in production code
- Every new feature needs tests
- Every bug fix needs a regression test

---

## Questions?

- **Technical:** Open an issue with the question label
- **Security:** Email security@hummbl.io
- **General:** Reach out on the HUMMBL governance bus

---

**License:** Apache 2.0. By contributing, you agree that your contributions will be licensed under the same license.
