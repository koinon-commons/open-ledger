# Redaction and coarsening

## Withholding

`redact_assessment` builds a **new** `Assessment` without the named inputs and results, and without free-text `source_note` fields by default. The new record has its own `content_hash`. The ledger entry stores only labels such as `withheld_result:KEY`. Because redaction happens before `publish_assessments`, the original values are never written. The test `test_L3` and the [redaction notebook](../book/03_redaction.ipynb) search the ledger bytes for withheld values and find none.

What stays visible: that a key was withheld (the label names it), and the number and names of the remaining results. If the existence of a key is itself sensitive, choose a neutral key name.

Redaction does not record a link between the original and the redacted record. Anyone holding the original can recompute the redacted hash, but the ledger itself cannot prove that a redaction was faithful.

## Location coarsening

`coarsen_location(location, target_precision_m)` snaps latitude to a grid with step $\Delta$ and longitude to a grid with step $\Delta_\lambda$:

$$
\Delta = \frac{\text{target\_precision\_m}}{111\,000}\ \text{degrees},\qquad
\varphi' = \Delta\,\operatorname{round}(\varphi/\Delta),\qquad
\Delta_\lambda = \frac{\Delta}{\cos\varphi_e},\quad
\lambda' = \Delta_\lambda\,\operatorname{round}(\lambda/\Delta_\lambda),
$$

where $\varphi_e = \min(90^\circ,\ |\varphi'| + \Delta/2)$ is the edge of the snapped latitude band nearest a pole. A degree of longitude is shortest there, so every east-west cell in the band is at least the target wide. If $\Delta_\lambda \ge 360^\circ$ (a band touching or very near a pole) the cell is the whole circle of latitude and $\lambda' = 0$. Longitude is wrapped into $[-180, 180)$.

The constant 111 000 m per degree is the approximate length of one degree of latitude. It is an ILLUSTRATIVE constant recorded in `METHODS.md`, not drawn from a source file.

### Accuracy of the grid, measured

In both directions the displacement is at most half a cell, i.e. about half the target. North-south the step is exact. East-west the step is divided by $\cos\varphi_e$, so one cell is about the target wide in metres at any latitude.

![Coarsening displacement vs latitude](../img/coarsening_latitude.png)

*Figure. 2000 SYNTHETIC random points per latitude band, seed 1, target 1000 m, run through the shipped `coarsen_location`; displacements converted to metres on a sphere of radius 6371 km. Data: `docs/data/coarsening.json`.*

The measured maximum displacement is between 500.1 and 501.2 m in both axes at every band from the equator to 80 degrees (the excess over 500 m is sphere-geometry and rounding slack). The returned `precision_m` is `max(original, target)` and is now a lower bound on the cell size in both directions. Cells in a band are slightly wider than the target away from the pole-ward edge, never narrower. The 111 000 m per degree constant is an approximation.

!!! note "Behaviour change in v0.1.1"
    Before v0.1.1 the longitude step was not scaled, so the east-west displacement fell from about 500 m at the equator to about 90 m at 80 degrees while `precision_m` still reported the target. Locations coarsened with v0.1.0 are finer east-west than their `precision_m` says.

Coarsening is deterministic and unkeyed. It reduces precision; it is not differential privacy, and repeated releases of the same point at different grid sizes can be intersected.
