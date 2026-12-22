"""Withhold a result, coarsen a location, and confirm the value is absent from the ledger.

Run: uv run python examples/03_redact_and_coarsen.py
"""

import tempfile
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Location, Provenance, Quantity

from open_ledger import coarsen_location, publish_assessments, redact_assessment


def main() -> int:
    a = Assessment(
        building_id="SYN-001",
        method_name="demo-screen",
        method_version="0.1.0",
        inputs={"inventory": Provenance.SYNTHETIC},
        results={
            "r": Quantity(value=0.012, unit="1/year", provenance=Provenance.SYNTHETIC),
            "private": Quantity(value=31337.0, unit="count", provenance=Provenance.SYNTHETIC),
        },
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
    )
    red, labels = redact_assessment(a, withhold_results=["private"])
    ledger = Path(tempfile.mkdtemp()) / "ledger"
    publish_assessments(ledger, [red], redactions_by_id={"SYN-001": labels})
    blob = b"".join(p.read_bytes() for p in ledger.rglob("*.json"))
    print("labels:", labels)
    print("withheld value present:", b"31337" in blob)

    loc = Location(latitude=45.5231, longitude=-122.6765, precision_m=10.0)
    coarse, notes = coarsen_location(loc, 1000.0)
    print("coarsened:", coarse.latitude, coarse.longitude, coarse.precision_m, notes)
    return 1 if b"31337" in blob else 0


if __name__ == "__main__":
    raise SystemExit(main())
