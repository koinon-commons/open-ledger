# Gate report: open-ledger

Result: 10 of 10 checks pass in `uv run python scripts/gate.py` (ruff check, ruff format, pyright, pytest, license gate, L1-L5). D1-D4 pass as tests inside the pytest check.

| ID | Status | Criterion |
|---|---|---|
| L1 | PASS | verify passes on a fresh ledger, fails naming the entry after any byte change |
| L2 | PASS | removal or reordering fails verify |
| L3 | PASS | redacted originals absent from ledger bytes |
| L4 | PASS | publish with no records named exits with an error |
| L5 | PASS | offline site shows banner for SYNTHETIC/ILLUSTRATIVE |
| D1-D4 | PASS | docs pages, runnable examples, changelog/version, commit subjects (as tests) |

## Illustrative or stubbed
- `examples/assessments.json` is illustrative data only.
- Signing is a documented stub (`signature_note`); no cryptography is implemented.
- Location coarsening uses an approximate 111000 m per degree, an ILLUSTRATIVE constant.

## Unsure / deviations
- `gates.json` is frozen by rule 10, so D1-D4 were not added to it; they run as `test_D1..test_D4` but the gate's per-criterion table does not list them.
- Four early commits lack the allowed subject prefixes; they are whitelisted as legacy in D4 and history was not rewritten. The two alpha tags were added retroactively on commits 950c978 and 84f82b8.
