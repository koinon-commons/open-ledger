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

The latitude step is `target / 111000` degrees. The longitude step is that value divided by `cos(latitude)`, taken at the pole-ward edge of the snapped latitude band, so the east-west cell is also about `target` metres wide at any latitude. Both displacements are within half a target of the original. In bands that reach a pole the cell is the whole ring and longitude becomes 0. Before v0.1.1 the longitude step was not scaled and east-west cells were narrower than requested away from the equator. See [Redaction and coarsening](../theory/redaction.md) for measured numbers.

The returned `Location` has `precision_m = max(original, target)`, which is now a lower bound on the cell size in both directions. `coarsen_location` returns a location; putting it into an `Assessment` is up to your own pipeline, since `open-ledger` itself does not read a location from the assessment.
