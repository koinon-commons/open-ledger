# Decisions

- Stored each ledger entry as a numbered JSON file (`entries/000000.json`, ...) with a `head.json` pointer recording entry count and head hash so that tampering, removal (including tail truncation), or reordering are all detected by `verify`.
- Left optional asymmetric signing as a documented stub (`signature_note`) rather than implementing custom cryptography.
