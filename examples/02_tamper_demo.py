"""Edit one entry of a SYNTHETIC ledger and watch verification name it.

Run: uv run python examples/02_tamper_demo.py
"""

import json
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger import publish_assessments, verify_ledger


def make(i: int) -> Assessment:
    return Assessment(
        building_id=f"SYN-{i:03d}",
        method_name="demo-screen",
        method_version="0.1.0",
        inputs={"inventory": Provenance.SYNTHETIC},
        results={"r": Quantity(value=0.01 * i, unit="1/year", provenance=Provenance.SYNTHETIC)},
        seed=i,
        timestamp=datetime(2026, 1, i, tzinfo=UTC),
    )


def main() -> int:
    ledger = Path(tempfile.mkdtemp()) / "ledger"
    publish_assessments(ledger, [make(i) for i in range(1, 5)])
    print("before:", verify_ledger(ledger).ok)
    path = ledger / "entries" / "000002.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["assessment"]["results"]["r"]["value"] = 0.999
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    after = verify_ledger(ledger)
    print("after: ", after.ok, after.failed_entry)
    return 0 if (not after.ok and after.failed_entry == "000002.json") else 1


if __name__ == "__main__":
    raise SystemExit(main())
