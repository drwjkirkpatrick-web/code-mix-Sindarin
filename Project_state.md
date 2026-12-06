# Project State: code-mix-Sindarin

> **Last updated:** 2026-12-05
> **Current phase:** maintenance
> **Overall health:** green

---

## 1. Goal (1–2 sentences)

Provide an offline, canon-only English–Sindarin dictionary and reversible code-mixing CLI for friends, with explicit attestation sources and no claim of real encryption.

## 2. Current Status
### Done
- [x] Canon research: Late Sindarin scope; Neo-Sindarin and Quenya excluded
- [x] 60 sourced vocabulary entries and 33 canonical phrase records
- [x] Longest-match plain translation and tagged lossless substitution engine
- [x] CLI: mix, unmix, encode, decode, lookup, list, canon, audit, markdown
- [x] Data and behavioral test suites, docs, security policy, CI scaffold
- [x] 26 tests passing; compile checks clean
- [x] Wheel built and installed in a clean venv; packaged data verified
- [x] Canon audit and real CLI demos verified
- [x] GitHub publication: initial commit fccafde
- [x] GitHub Actions green on Python 3.10 and 3.12

### In Progress
- None

### Not Started
- [ ] Optional Web UI or JSON API (not requested in the initial scope)

## 3. Architecture & Key Decisions
| Decision | Rationale | Date |
|---|---|---|
| Canon-only Late Sindarin dataset | Prevent Neo-Sindarin/film forms from being mislabeled as Tolkien | 2026-12-05 |
| Per-entry source URL + manuscript reference | Users can independently audit each form | 2026-12-05 |
| Longest phrase match before vocabulary | Avoid word-by-word pseudo-translation of attested phrases | 2026-12-05 |
| Tagged replacement retains original English | Exact decode even with aliases, whitespace, Unicode, and tag-like input | 2026-12-05 |
| Python stdlib runtime, pytest for development | Small offline tool with minimal setup | 2026-12-05 |

## 4. Blockers & Risks
- **Risk:** Users may mistake obfuscation for security → README, `SECURITY.md`, CLI epilog, and help text explicitly reject encryption claims.
- **Risk:** An inferred English gloss could be treated as a Tolkien gloss → notes required on uncertain entries and tests pin sensitive cases.
- **Risk:** Canonical data and generated list drift → CI regenerates `docs/TRANSLATIONS.md` and fails on diffs.

## 5. Next Step (only ONE)

> **Next:** Optionally tag `v0.1.0`; no required implementation work remains in the initial scope.

## 6. Environment & Tooling Notes
- Runtime: Python 3.10+; development venv uses uv-managed CPython 3.12
- Install: `.venv/bin/python -m pip install -e '.[dev]'`
- Test: `.venv/bin/python -m compileall -q src tests tools && .venv/bin/python -m pytest -q`
- Data audit: `.venv/bin/sindarin audit`
- Hermes skills: grounded-citations, research-toolkit, software-development-workflows, github, project-state-management

## 7. Recent Session Log
- 2026-12-05: Researched canonical Sindarin sources and fetched 60 Eldamo entries; built 93-entry sourced dataset, CLI, tests, and documentation scaffold.
- 2026-12-05: Published fccafde to GitHub `main`; verified clean wheel install, 26 tests, canon audit, and green CI on Python 3.10/3.12.

## 8. References
- Canon policy: `docs/CANON.md`
- Translation list: `docs/TRANSLATIONS.md`
- Security boundary: `SECURITY.md`
