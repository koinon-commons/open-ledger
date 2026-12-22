# Verify in CI

`verify` exits with 0 on success and 1 on failure, printing the first failing entry to standard error.

```yaml
- name: Verify published ledger
  run: |
    uv run open-ledger verify ledger/
```

A failing run prints one line naming the first bad entry. Editing an entry's own fields gives, for example:

```text
VERIFY FAILED (000001.json): Entry hash mismatch in 000001.json.
```

Editing the assessment inside an entry is caught as soon as the entry is parsed, and reads `Corrupted entry 000002.json: ... content_hash does not match assessment contents`.

This catches edits, removals, reordering and appends that were not made through `publish`. It does **not** catch a consistent rewrite or a tail rollback; pair it with [an anchored head hash](anchor_head.md).
