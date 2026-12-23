# %% [markdown]
# # 3. Redaction and location coarsening
#
# `redact_assessment` removes fields **before** publication and records only labels. This
# notebook checks, by searching the bytes of the ledger, that withheld values are absent.
# Data are SYNTHETIC.

# %%
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger import publish_assessments, redact_assessment, verify_ledger

a = Assessment(
    building_id="SYN-001",
    method_name="demo-screen",
    method_version="0.1.0",
    inputs={"inventory": Provenance.SYNTHETIC, "owner_note": Provenance.ASSUMED},
    results={
        "r": Quantity(
            value=0.012,
            unit="1/year",
            provenance=Provenance.SYNTHETIC,
            source_note="CONFIDENTIAL-TOKEN-7731",
        ),
        "withheld_me": Quantity(value=424242.0, unit="count", provenance=Provenance.SYNTHETIC),
    },
    seed=1,
    timestamp=datetime(2026, 1, 1, tzinfo=UTC),
)
red, labels = redact_assessment(a, withhold_results=["withheld_me"], withhold_inputs=["owner_note"])
print(labels)
print("results kept:", list(red.results))
print("hash changed:", a.content_hash != red.content_hash)

# %%
ledger = Path(tempfile.mkdtemp()) / "ledger"
publish_assessments(ledger, [red], redactions_by_id={"SYN-001": labels})
blob = b"".join(p.read_bytes() for p in ledger.rglob("*.json"))
for needle in (b"424242", b"CONFIDENTIAL-TOKEN-7731", b'"owner_note":', b'"withheld_me":'):
    print(needle.decode(), "present in ledger bytes:", needle in blob)
print("key names appear only inside labels:", b"withheld_result:withheld_me" in blob)
print(verify_ledger(ledger).ok)

# %% [markdown]
# The labels (`withheld_result:withheld_me`) do name the key, so the *existence* of a withheld
# key is public. Choose key names with that in mind.
#
# ## Location coarsening
#
# `coarsen_location` snaps latitude to a grid of `target / 111000` degrees and longitude to a grid of the same step divided by `cos(latitude)`. We
# measure what that does to real displacement, using random SYNTHETIC points.

# %%
import json

rows = json.loads(Path("docs/data/coarsening.json").read_text(encoding="utf-8"))["rows"]
print("lat  ns_max(m)  ew_max(m)  ew_median(m)")
for r in rows:
    print(f"{r['lat']:>3}  {r['ns_max']:>9.1f}  {r['ew_max']:>9.1f}  {r['ew_p50']:>11.1f}")

# %% [markdown]
# ![Coarsening displacement vs latitude](../../img/coarsening_latitude.png)
#
# For a 1000 m target the north-south displacement never exceeds 500 m (half the cell) at any
# latitude. Since v0.1.1 the east-west step is scaled by `1 / cos(latitude)`, so east-west
# displacement also stays at about half a cell (maximum about 501 m, the excess being
# sphere-geometry and rounding slack). Before v0.1.1 it shrank to about
# 90 m at 80 degrees. The `precision_m` written to the output location (1000 m) is now a
# lower bound on the cell size in both directions. See [Limitations](../../limitations/).
