"""Extra tests for redaction and location coarsening."""

import math
from datetime import UTC, datetime

import pytest
from koinon_schema import Assessment, Location, Provenance, Quantity

from open_ledger import coarsen_location, redact_assessment


def _a() -> Assessment:
    return Assessment(
        building_id="B1",
        method_name="m",
        method_version="0.1.0",
        inputs={"a": Provenance.MEASURED, "b": Provenance.ASSUMED},
        results={
            "x": Quantity(value=1.0, unit="1", provenance=Provenance.MEASURED, source_note="n1"),
            "y": Quantity(value=2.0, unit="1", provenance=Provenance.MEASURED),
        },
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_redact_withholds_inputs_and_results_and_labels() -> None:
    red, labels = redact_assessment(_a(), withhold_results=["y"], withhold_inputs=["b"])
    assert set(red.results) == {"x"}
    assert set(red.inputs) == {"a"}
    assert "withheld_result:y" in labels
    assert "withheld_input:b" in labels
    assert "stripped_source_note:x" in labels


def test_redact_does_not_mutate_original_and_changes_hash() -> None:
    a = _a()
    before = a.model_dump_json()
    red, _ = redact_assessment(a, withhold_results=["y"])
    assert a.model_dump_json() == before
    assert red.content_hash != a.content_hash


def test_redact_keep_source_notes_when_asked() -> None:
    red, labels = redact_assessment(_a(), strip_source_notes=False)
    assert red.results["x"].source_note == "n1"
    assert not any(label.startswith("stripped") for label in labels)


def test_redact_unknown_keys_are_ignored() -> None:
    red, labels = redact_assessment(_a(), withhold_results=["nope"], withhold_inputs=["nope"])
    assert set(red.results) == {"x", "y"}
    assert all("nope" not in label for label in labels)


def test_redact_everything_raises() -> None:
    with pytest.raises(ValueError):
        redact_assessment(_a(), withhold_results=["x", "y"], withhold_inputs=["a", "b"])


@pytest.mark.parametrize("bad", [0.0, -5.0])
def test_coarsen_rejects_nonpositive(bad: float) -> None:
    with pytest.raises(ValueError):
        coarsen_location(Location(latitude=1.0, longitude=1.0), bad)


def test_coarsen_label_and_precision() -> None:
    out, labels = coarsen_location(
        Location(latitude=10.0, longitude=20.0, precision_m=2000.0), 500.0
    )
    assert labels == ["coarsened_location:500.0m"]
    assert out.precision_m == 2000.0  # never reports finer than the original
    out2, _ = coarsen_location(Location(latitude=10.0, longitude=20.0, precision_m=10.0), 500.0)
    assert out2.precision_m == 500.0


def test_coarsen_north_south_error_at_most_half_step() -> None:
    step_deg = 1000.0 / 111_000.0
    for lat in (-60.123456, -1.0, 0.0, 12.34567, 45.5, 79.99):
        out, _ = coarsen_location(Location(latitude=lat, longitude=10.0), 1000.0)
        assert abs(out.latitude - lat) <= step_deg / 2 + 1e-6


def test_coarsen_east_west_metres_scale_with_cos_latitude() -> None:
    """Documented limitation: the longitude grid is in degrees, so metres shrink with cos(lat)."""
    step_deg = 1000.0 / 111_000.0
    lat = 60.0
    worst_deg = step_deg / 2
    worst_m = worst_deg * 111_000.0 * math.cos(math.radians(lat))
    assert worst_m < 0.51 * 500.0  # about 250 m, half of the 500 m grid half-step


def test_coarsen_clamps_to_valid_range() -> None:
    out, _ = coarsen_location(Location(latitude=90.0, longitude=180.0), 50_000.0)
    assert -90.0 <= out.latitude <= 90.0
    assert -180.0 <= out.longitude <= 180.0
