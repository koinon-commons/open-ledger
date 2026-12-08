# Decisions

- Stored each ledger entry as a numbered JSON file (`entries/000000.json`, ...) with a `head.json` pointer recording entry count and head hash so that tampering, removal (including tail truncation), or reordering are all detected by `verify`.
- One-time exception to hard rule 10 (catch-up unit): appended criteria D1-D4 to `gates.json` (additions only; no existing criterion edited). `scripts/gate.py` already runs every `gates.json` criterion via `pytest -k <id>`, so it needed no change. The D1-D4 tests, docs pages, CHANGELOG and tags already existed; no behaviour changed and no tags were moved.
- Left optional asymmetric signing as a documented stub (`signature_note`) rather than implementing custom cryptography.
