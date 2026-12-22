# Publish a subset

Publication is explicit. The CLI requires `--ids` and exits with code 2 if none are given or none match.

```bash
uv run open-ledger publish records.json --ids B-17 B-23 --ledger out/ledger
```

`records.json` may be a single assessment object or a list. Records not named are never read into the ledger. Publishing again to the same `--ledger` appends: the new entries continue from the stored head.

In Python:

```python example
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger import publish_assessments, verify_ledger


def make(i):
    return Assessment(
        building_id=f"B-{i}",
        method_name="demo",
        method_version="0.1.0",
        inputs={"x": Provenance.ILLUSTRATIVE},
        results={"r": Quantity(value=0.1 * i, unit="1", provenance=Provenance.ILLUSTRATIVE)},
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
    )


d = Path(tempfile.mkdtemp()) / "ledger"
publish_assessments(d, [make(1), make(2)])
publish_assessments(d, [make(3)])  # appends as entry 000002
assert verify_ledger(d).entries_checked == 3
```

An empty list raises `ValueError`.
