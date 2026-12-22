# %% [markdown]
# # 5. Provenance tags and banners
#
# Every quantity carries one of five tags from `koinon-schema`. `combine` picks the least
# direct tag for a record, and the site shows a banner when that tag needs one.

# %%
from koinon_schema import Provenance, combine, requires_banner

for tag in Provenance:
    print(f"{tag.value:<13} banner required: {requires_banner(tag)}")

# %% [markdown]
# Combining tags:

# %%
cases = [
    [Provenance.MEASURED, Provenance.MEASURED],
    [Provenance.MEASURED, Provenance.ASSUMED],
    [Provenance.MEASURED, Provenance.DEFAULT],
    [Provenance.MEASURED, Provenance.ILLUSTRATIVE],
    [Provenance.ILLUSTRATIVE, Provenance.SYNTHETIC],
]
for tags in cases:
    out = combine(tags)
    print([t.value for t in tags], "->", out.value, "| banner:", requires_banner(out))

# %% [markdown]
# One ILLUSTRATIVE or SYNTHETIC entry puts a banner on the ledger index, because the site
# combines the tags of all entries. This is deliberate: a mixed ledger should not look
# measured.
