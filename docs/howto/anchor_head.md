# Anchor the head hash

A chain verifies against itself. To detect rollback or a consistent rewrite, compare its head with a value recorded elsewhere.

1. After publishing, read the head:

   ```bash
   cat out/ledger/head.json
   ```

   ```json
   {"count": 2, "head_hash": "..."}
   ```

2. Record `count` and `head_hash` somewhere the ledger operator cannot silently change: a tagged release note, a signed message, an independent log, a printed notice.
3. When you receive a copy, run `verify`, then compare:

```python example
import json
import tempfile
from pathlib import Path

from open_ledger import verify_ledger
import sys

sys.path.insert(0, "scripts/figures")
import campaigns

d = campaigns.make_ledger(3)
assert verify_ledger(d).ok
published = json.loads((d / "head.json").read_text(encoding="utf-8"))


def matches_anchor(ledger: Path, anchor: dict) -> bool:
    got = json.loads((ledger / "head.json").read_text(encoding="utf-8"))
    return verify_ledger(ledger).ok and got == anchor


assert matches_anchor(d, published)
```

The [tamper notebook](../book/02_tamper_detection.ipynb) shows a rollback and a full rewrite that both pass `verify` but fail this comparison. The `open-ledger` CLI has no `--anchor` option; `verify` only checks the ledger against itself, so the comparison above is yours to do. When you append later, anchor again; an old anchor is a prefix check (the first `count` entries of the new ledger must hash to the old `head_hash`), which the package does not provide a function for.
