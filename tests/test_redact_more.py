"""Extra tests for redaction and location coarsening."""

import math
import random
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


def _dist_m(lat1: float, lon1: float, lat2: float, lon2: float) -> tuple[float, float]:
    """North-south and east-west displacement in metres on a 6371 km sphere (mid-latitude)."""
    r = 6_371_000.0
    dn = math.radians(lat2 - lat1) * r
    de = math.radians(lon2 - lon1) * r * math.cos(math.radians((lat1 + lat2) / 2))
    return abs(dn), abs(de)


@pytest.mark.parametrize("lat", [0.0, 30.0, 60.0, 80.0, -80.0, 85.0])
def test_coarsen_east_west_displacement_matches_request_at_any_latitude(lat: float) -> None:
    rng = random.Random(7)
    target = 1000.0
    worst_ns = worst_ew = 0.0
    for _ in range(500):
        loc = Location(latitude=lat + rng.uniform(-0.3, 0.3), longitude=rng.uniform(-100, 100))
        out, _ = coarsen_location(loc, target)
        dn, de = _dist_m(loc.latitude, loc.longitude, out.latitude, out.longitude)
        worst_ns, worst_ew = max(worst_ns, dn), max(worst_ew, de)
    # Half a cell is the largest possible displacement; allow rounding and sphere slack.
    assert worst_ns <= target / 2 * 1.02
    assert worst_ew <= target / 2 * 1.02
    # The grid is not finer than requested: displacements approach half a cell.
    assert worst_ew >= target / 2 * 0.8


def test_coarsen_at_80_degrees_east_west_cell_is_about_the_target() -> None:
    target = 1000.0
    lat_step = target / 111_000.0
    lons = sorted(
        {
            coarsen_location(Location(latitude=80.0, longitude=10.0 + i * 1e-4), target)[
                0
            ].longitude
            for i in range(0, 1000)
        }
    )
    assert len(lons) >= 2
    gap = lons[1] - lons[0]
    metres = gap * 111_000.0 * math.cos(math.radians(80.0))
    assert 990.0 <= metres <= 1000.0 / math.cos(math.radians(80.0 + lat_step)) * 1.0 + 1.0
    assert metres > 0.95 * target  # the old grid gave about 174 m here


def test_coarsen_precision_m_is_a_lower_bound_on_cell_width() -> None:
    """precision_m is the grid size; no east-west cell is narrower than it."""
    target = 5000.0
    for lat in (0.0, 45.0, 70.0, 80.0, 88.0):
        lons = sorted(
            {
                coarsen_location(Location(latitude=lat, longitude=-50.0 + i * 0.001), target)[
                    0
                ].longitude
                for i in range(0, 20000)
            }
        )
        lat_c = coarsen_location(Location(latitude=lat, longitude=0.0), target)[0].latitude
        width_m = min(b - a for a, b in zip(lons, lons[1:], strict=False)) * 111_000.0
        # Narrowest point of the cell is at the pole-ward edge, which is where the step is set.
        assert width_m * math.cos(math.radians(abs(lat_c))) >= target * 0.99 - 1.0


def test_coarsen_is_deterministic_and_idempotent() -> None:
    loc = Location(latitude=80.1234, longitude=33.3333)
    once, _ = coarsen_location(loc, 1000.0)
    twice, _ = coarsen_location(once, 1000.0)
    again, _ = coarsen_location(loc, 1000.0)
    assert (once.latitude, once.longitude) == (again.latitude, again.longitude)
    assert abs(twice.latitude - once.latitude) < 1e-5
    assert abs(twice.longitude - once.longitude) < 1e-4


@pytest.mark.parametrize("lat", [90.0, -90.0, 89.999, -89.999])
def test_coarsen_poles_collapse_longitude_without_error(lat: float) -> None:
    out, _ = coarsen_location(Location(latitude=lat, longitude=123.0), 1000.0)
    assert -90.0 <= out.latitude <= 90.0
    assert out.longitude == 0.0
    assert math.isfinite(out.latitude)


def test_coarsen_longitude_wraps_at_antimeridian() -> None:
    out, _ = coarsen_location(Location(latitude=0.0, longitude=180.0), 1000.0)
    assert -180.0 <= out.longitude <= 180.0
    assert abs(abs(out.longitude) - 180.0) < 0.01


def test_coarsen_clamps_to_valid_range() -> None:
    out, _ = coarsen_location(Location(latitude=90.0, longitude=180.0), 50_000.0)
    assert -90.0 <= out.latitude <= 90.0
    assert -180.0 <= out.longitude <= 180.0
