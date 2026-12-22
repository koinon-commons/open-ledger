# Redaction and coarsening

## Withholding

`redact_assessment` builds a **new** `Assessment` without the named inputs and results, and without free-text `source_note` fields by default. The new record has its own `content_hash`. The ledger entry stores only labels such as `withheld_result:KEY`. Because redaction happens before `publish_assessments`, the original values are never written. The test `test_L3` and the [redaction notebook](../book/03_redaction.ipynb) search the ledger bytes for withheld values and find none.

What stays visible: that a key was withheld (the label names it), and the number and names of the remaining results. If the existence of a key is itself sensitive, choose a neutral key name.

Redaction does not record a link between the original and the redacted record. Anyone holding the original can recompute the redacted hash, but the ledger itself cannot prove that a redaction was faithful.

## Location coarsening

`coarsen_location(location, target_precision_m)` snaps coordinates to a grid with step

$$
\Delta = \frac{\text{target\_precision\_m}}{111\,000}\ \text{degrees},\qquad
\varphi' = \Delta\,\operatorname{round}(\varphi/\Delta),\quad
\lambda' = \Delta\,\operatorname{round}(\lambda/\Delta).
$$

The constant 111 000 m per degree is the approximate length of one degree of latitude. It is an ILLUSTRATIVE constant recorded in `METHODS.md`, not drawn from a source file.

### Accuracy of the grid, measured

North-south, the step is exact: the displacement is at most $\Delta/2$, i.e. half the target. East-west, one degree of longitude spans about $111\,000\cos\varphi$ metres, so the east-west cell is narrower than the target by a factor of $\cos\varphi$.

![Coarsening displacement vs latitude](../img/coarsening_latitude.png)

*Figure. 2000 SYNTHETIC random points per latitude band, seed 1, target 1000 m, run through the shipped `coarsen_location`; displacements converted to metres on a sphere of radius 6371 km. Data: `docs/data/coarsening.json`.*

The measured maximum east-west displacement falls from about 500 m at the equator to about 90 m at 80 degrees (see the data file). The returned `precision_m` is `max(original, target)`, which is therefore an overstatement of east-west coarseness away from the equator. Treat it as a latitude-only guarantee. This is listed in [Limitations](../limitations.md).

Coarsening is deterministic and unkeyed. It reduces precision; it is not differential privacy, and repeated releases of the same point at different grid sizes can be intersected.
