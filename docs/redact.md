# open_ledger.redact

Purpose: coarsen location precision or withhold fields before publishing. Records that a redaction happened (labels only), never the original value.

Inputs: a `Location` or `Assessment`, plus what to withhold. Outputs: the redacted copy and redaction labels.

```python example
from datetime import UTC, datetime
from koinon_schema import Assessment, Provenance, Quantity
from open_ledger.redact import redact_assessment

a = Assessment(
    building_id="B1",
    method_name="demo",
    method_version="0.1.0",
    inputs={"x": Provenance.ILLUSTRATIVE},
    results={"secret": Quantity(value=42.5, unit="1", provenance=Provenance.ILLUSTRATIVE)},
    seed=1,
    timestamp=datetime(2026, 1, 1, tzinfo=UTC),
)
red, labels = redact_assessment(a, withhold_results=["secret"])
assert "secret" not in red.results and labels
```

See [Redaction and coarsening](theory/redaction.md) for what is and is not hidden and for measured grid accuracy.

## Reference

::: open_ledger.redact
