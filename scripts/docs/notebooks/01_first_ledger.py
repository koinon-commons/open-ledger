# %% [markdown]
# # 1. Your first ledger
#
# This notebook publishes two records from `examples/assessments.json` into a fresh ledger,
# looks at the files on disk and verifies the chain. The records are **ILLUSTRATIVE** and
# **SYNTHETIC** example data shipped with the repository; they are not real assessments.
#
# Every output below was produced by running this notebook. Hashes and timestamps differ on
# each run because an entry stores the time it was appended.

# %%
import json
import tempfile
from pathlib import Path

from koinon_schema import Assessment

from open_ledger import publish_assessments, verify_ledger

items = json.loads(Path("examples/assessments.json").read_text(encoding="utf-8"))
assessments = [Assessment.model_validate(i) for i in items]
for a in assessments:
    print(a.building_id, a.method_name, a.overall_provenance.value, a.content_hash[:12])

# %% [markdown]
# `Assessment` comes from `koinon-schema`. Its `content_hash` is computed when the record is
# validated and covers every other field. The ledger stores that hash again in each entry.

# %%
ledger = Path(tempfile.mkdtemp()) / "ledger"
entries = publish_assessments(ledger, assessments)
print("entries written:", len(entries))
print(sorted(p.relative_to(ledger).as_posix() for p in ledger.rglob("*.json")))

# %% [markdown]
# ## What is on disk
#
# `head.json` records the entry count and the hash of the last entry. Entries are numbered
# JSON files.

# %%
print((ledger / "head.json").read_text(encoding="utf-8"))

# %%
e0 = json.loads((ledger / "entries" / "000000.json").read_text(encoding="utf-8"))
print({k: (v if k != "assessment" else "...") for k, v in e0.items()})

# %% [markdown]
# Entry 0 points at `GENESIS`. Entry 1 must point at entry 0's `entry_hash`:

# %%
e1 = json.loads((ledger / "entries" / "000001.json").read_text(encoding="utf-8"))
print("entry 1 prev_hash == entry 0 entry_hash:", e1["prev_hash"] == e0["entry_hash"])

# %% [markdown]
# ## Verify

# %%
result = verify_ledger(ledger)
print(result)

# %% [markdown]
# `VerifyResult.ok` is `True` and `entries_checked` is 2. `verify_ledger` reads files only; it
# needs no network and no key. Next: [tampering](02_tamper_detection.ipynb).
