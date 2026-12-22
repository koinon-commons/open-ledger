# %% [markdown]
# # 6. Cost: time and disk vs ledger length
#
# Real timings recorded in `docs/data/scaling.json` by `scripts/figures/make_more_figures.py`
# (SYNTHETIC ledgers). They depend on the machine and disk.

# %%
import json
from pathlib import Path

doc = json.loads(Path("docs/data/scaling.json").read_text(encoding="utf-8"))
print(doc["meta"])
print("     n  publish_s  verify_s  KiB")
for r in doc["rows"]:
    print(f"{r['n']:>6}  {r['publish_s']:>9.3f}  {r['verify_s']:>8.3f}  {r['bytes'] / 1024:>6.0f}")

# %% [markdown]
# ![Scaling](../../img/scaling.png)

# %%
for r in doc["rows"]:
    print(f"n={r['n']:>5}  first/warm verify ratio = {r['verify_first_s'] / r['verify_s']:.0f}")

# %% [markdown]
# On this machine the first verification of freshly written files is many times slower than a
# warm pass, and the warm timings are noisy (n = 500 is slower than n = 1000). Both effects come
# from the file system, not from the algorithm: `verify_ledger` makes one pass over the entries,
# so its work is linear in the number of entries. Every verification re-reads and re-hashes the
# whole chain; there is no incremental or Merkle shortcut in this version. Treat these numbers
# as indicative, and measure on your own storage if cost matters.
