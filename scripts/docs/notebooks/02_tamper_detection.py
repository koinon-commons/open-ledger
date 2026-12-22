# %% [markdown]
# # 2. Tamper detection, and what it cannot detect
#
# First a single edit, then the full campaign recorded in `docs/data/tamper_campaign.json`,
# then two attacks that verification is **not** built to stop. All ledgers are SYNTHETIC.

# %%
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "scripts/figures")
import campaigns

from open_ledger import verify_ledger

d = campaigns.make_ledger(5)
print("before:", verify_ledger(d))

# %% [markdown]
# Change one result value in entry 2 and write the file back:

# %%
p = d / "entries" / "000002.json"
data = json.loads(p.read_text(encoding="utf-8"))
print("old value:", data["assessment"]["results"]["r"]["value"])
data["assessment"]["results"]["r"]["value"] = 0.999
p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print("after: ", verify_ledger(d))

# %% [markdown]
# The verifier stops at the first failure and names the file. Because `koinon-schema` checks an
# assessment's own `content_hash` when the entry is parsed, an edit to the assessment surfaces
# as `Corrupted entry ...`; an edit to the entry's own fields surfaces as `Entry hash mismatch`.
#
# ## The campaign
#
# `campaigns.tamper_campaign` applies 13 kinds of edit to each entry of a 6-entry ledger
# (removing, swapping, appending, editing fields, flipping one raw byte) and records what the
# shipped verifier says.

# %%
res = campaigns.tamper_campaign(6)
cells = res["cells"]
print("applicable cases:", len(cells))
print("rejected:", sum(c["detected"] for c in cells))
print("accepted:", [c for c in cells if not c["detected"]])

# %% [markdown]
# ![Tamper campaign](../../img/tamper_campaign.png)
#
# For most edits the verifier names the edited entry. One exception is worth knowing: when
# an entry file is deleted, the count in `head.json` no longer matches the number of files and
# the verifier reports the *end of the range* rather than the missing file.

# %%
deleted = [c for c in cells if c["mutation"] == "delete entry file"]
for c in deleted:
    print("deleted entry", c["entry"], "-> reported", c["failed_entry"])

# %% [markdown]
# ## Attacks that pass verification
#
# A hash chain proves internal consistency. If an attacker controls the whole directory, they
# can rewrite it consistently. Two real experiments:

# %%
for r in campaigns.known_limit_experiments(6):
    print(r["name"])
    print("  verify ok:", r["verify_ok"])
    print("  ", r["note"])

# %% [markdown]
# Both pass `verify`. The defence is outside the package: publish the head hash (the
# `head_hash` in `head.json`) somewhere the ledger operator cannot rewrite, and compare it to
# the head of any copy you receive. See [How to anchor the head hash](../../howto/anchor_head/).

# %%
head = json.loads((d / "head.json").read_text(encoding="utf-8"))
print("count:", head["count"], "head_hash:", head["head_hash"][:16], "...")
