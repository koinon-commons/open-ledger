# Coarsen a location

```python example
from koinon_schema import Location

from open_ledger import coarsen_location

loc = Location(latitude=37.77493, longitude=-122.41942, precision_m=10.0)
coarse, labels = coarsen_location(loc, 1000.0)
assert labels == ["coarsened_location:1000.0m"]
assert coarse.precision_m == 1000.0
assert abs(coarse.latitude - loc.latitude) <= 500 / 111_000 + 1e-6
```

The grid step is `target / 111000` degrees in both axes. North-south the result is within half a target of the original. East-west it is within half a target times `cos(latitude)` of the original, so the effective east-west cell is smaller than requested away from the equator. See [Redaction and coarsening](../theory/redaction.md) for measured numbers.

The returned `Location` has `precision_m = max(original, target)`. `coarsen_location` returns a location; putting it into an `Assessment` is up to your own pipeline, since `open-ledger` itself does not read a location from the assessment.
