"""Redaction helpers for withholding fields or coarsening locations before publication."""

from __future__ import annotations

import math

from koinon_schema import Assessment, Location


def coarsen_location(location: Location, target_precision_m: float) -> tuple[Location, list[str]]:
    """Coarsen a Location to target_precision_m without recording original coordinates.

    Latitude is snapped to a grid of ``target_precision_m / 111000`` degrees. The longitude
    step is that value divided by ``cos(phi_edge)``, where ``phi_edge`` is the edge of the
    snapped latitude band that lies closest to the nearest pole. A degree of longitude is
    shortest there, so every east-west cell in the band is at least ``target_precision_m``
    wide in metres (equal at ``phi_edge``, wider toward the equator). Where the longitude
    step would reach 360 degrees (bands that touch or lie very near a pole) the cell is the
    whole circle of latitude and longitude is set to 0.

    Parameters
    ----------
    location : Location
        Location to coarsen.
    target_precision_m : float
        Requested grid size in metres. Must be positive.

    Returns
    -------
    tuple of (Location, list of str)
        The coarsened location (``precision_m`` raised to at least the target) and the label
        ``coarsened_location:<target>m``. The original coordinates are not recorded.

    Raises
    ------
    ValueError
        If ``target_precision_m`` is not positive.

    Notes
    -----
    The 111 000 m per degree constant is an approximation of one degree of latitude on a
    sphere. Output coordinates are rounded to six decimals (about 0.1 m).
    """
    if target_precision_m <= 0:
        raise ValueError("target_precision_m must be positive.")
    lat_step = target_precision_m / 111_000.0
    lat = max(-90.0, min(90.0, round(location.latitude / lat_step) * lat_step))
    edge = min(90.0, abs(lat) + lat_step / 2.0)
    cos_edge = math.cos(math.radians(edge))
    lon_step = lat_step / cos_edge if cos_edge > 1e-12 else math.inf
    if lon_step >= 360.0:
        lon = 0.0
    else:
        lon = round(location.longitude / lon_step) * lon_step
        lon = (lon + 180.0) % 360.0 - 180.0
    coarsened = Location(
        latitude=round(lat, 6),
        longitude=round(lon, 6),
        precision_m=max(location.precision_m, target_precision_m),
        provenance=location.provenance,
    )
    return coarsened, [f"coarsened_location:{target_precision_m}m"]


def redact_assessment(
    assessment: Assessment,
    withhold_results: list[str] | None = None,
    withhold_inputs: list[str] | None = None,
    strip_source_notes: bool = True,
) -> tuple[Assessment, list[str]]:
    """Return a redacted copy of an Assessment and redaction labels (no original values).

    Parameters
    ----------
    assessment : Assessment
        Source assessment; it is not modified.
    withhold_results : list of str, optional
        Result keys to drop. Keys not present are ignored.
    withhold_inputs : list of str, optional
        Input keys to drop. Keys not present are ignored.
    strip_source_notes : bool, default True
        Remove free-text ``source_note`` from remaining results.

    Returns
    -------
    tuple of (Assessment, list of str)
        A new assessment (its content hash is recomputed) and labels such as
        ``withheld_result:KEY``, ``withheld_input:KEY`` and ``stripped_source_note:KEY``.

    Raises
    ------
    ValueError
        If nothing would remain of both inputs and results.
    """
    redactions: list[str] = []
    new_inputs = dict(assessment.inputs)
    for key in withhold_inputs or []:
        if key in new_inputs:
            del new_inputs[key]
            redactions.append(f"withheld_input:{key}")

    new_results = {}
    withhold_set = set(withhold_results or [])
    for key, qty in assessment.results.items():
        if key in withhold_set:
            redactions.append(f"withheld_result:{key}")
            continue
        if strip_source_notes and qty.source_note is not None:
            qty = qty.model_copy(update={"source_note": None})
            redactions.append(f"stripped_source_note:{key}")
        new_results[key] = qty

    if not new_inputs and not new_results:
        raise ValueError("Cannot redact every input and result from an Assessment.")

    redacted = Assessment(
        building_id=assessment.building_id,
        method_name=assessment.method_name,
        method_version=assessment.method_version,
        inputs=new_inputs,
        results=new_results,
        seed=assessment.seed,
        timestamp=assessment.timestamp,
    )
    return redacted, redactions
