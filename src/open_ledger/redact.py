"""Redaction helpers for withholding fields or coarsening locations before publication."""

from __future__ import annotations

from koinon_schema import Assessment, Location


def coarsen_location(location: Location, target_precision_m: float) -> tuple[Location, list[str]]:
    """Coarsen a Location to target_precision_m without recording original coordinates."""
    if target_precision_m <= 0:
        raise ValueError("target_precision_m must be positive.")
    deg_step = target_precision_m / 111_000.0
    lat = round(location.latitude / deg_step) * deg_step
    lon = round(location.longitude / deg_step) * deg_step
    lat = max(-90.0, min(90.0, round(lat, 6)))
    lon = max(-180.0, min(180.0, round(lon, 6)))
    coarsened = Location(
        latitude=lat,
        longitude=lon,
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
    """Return a redacted copy of an Assessment and redaction labels (no original values)."""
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
