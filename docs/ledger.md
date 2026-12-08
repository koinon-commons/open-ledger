# Module open_ledger.ledger

Purpose: append selected assessments as numbered JSON entries (`entries/000000.json`, ...) with `head.json`, and verify the chain.

Inputs: a ledger directory and a non-empty list of `Assessment`. Empty selection raises `ValueError`.
Outputs: `LedgerEntry` list; `verify_ledger` returns `VerifyResult` naming the first failing entry.

```python example
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from koinon_schema import Assessment, Provenance, Quantity
from open_ledger.ledger import publish_assessments, verify_ledger

a = Assessment(
    building_id="B1",
    method_name="demo",
    method_version="0.1.0",
    inputs={"x": Provenance.ILLUSTRATIVE},
    results={"r": Quantity(value=1.0, unit="1", provenance=Provenance.ILLUSTRATIVE)},
    seed=1,
    timestamp=datetime(2026, 1, 1, tzinfo=UTC),
)
d = Path(tempfile.mkdtemp()) / "ledger"
publish_assessments(d, [a])
assert verify_ledger(d).ok
```
