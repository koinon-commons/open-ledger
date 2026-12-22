# Withhold results or inputs

Redact first, publish second. `redact_assessment` returns a new record and labels; pass the labels to `publish_assessments` so the entry records what was done.

```bash
uv run open-ledger publish records.json --ids B-17 --ledger out/ledger --withhold-results cost_estimate
```

In Python:

```python example
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger import publish_assessments, redact_assessment

a = Assessment(
    building_id="B-17",
    method_name="demo",
    method_version="0.1.0",
    inputs={"x": Provenance.ILLUSTRATIVE},
    results={
        "r": Quantity(value=0.2, unit="1", provenance=Provenance.ILLUSTRATIVE),
        "cost_estimate": Quantity(value=987654.0, unit="USD", provenance=Provenance.ILLUSTRATIVE),
    },
    timestamp=datetime(2026, 1, 1, tzinfo=UTC),
)
red, labels = redact_assessment(a, withhold_results=["cost_estimate"])
d = Path(tempfile.mkdtemp()) / "ledger"
publish_assessments(d, [red], redactions_by_id={"B-17": labels})
assert b"987654" not in b"".join(p.read_bytes() for p in d.rglob("*.json"))
assert labels == ["withheld_result:cost_estimate"]
```

Notes:

* The label names the withheld key. If the key name is sensitive, rename it before publishing.
* `source_note` text is stripped from remaining results by default (`strip_source_notes=True`).
* The CLI applies `--withhold-results` to every selected record. `--withhold-inputs` exists only in the Python API.
* Redaction cannot remove everything: if no inputs and no results remain, `ValueError` is raised.
