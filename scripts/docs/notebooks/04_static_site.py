# %% [markdown]
# # 4. The static site
#
# `build_site` renders a ledger as plain HTML files with no scripts and no network access.
# Data are SYNTHETIC / ILLUSTRATIVE.

# %%
import tempfile
from pathlib import Path

from koinon_schema import Assessment
import json

from open_ledger import build_site, publish_assessments

items = json.loads(Path("examples/assessments.json").read_text(encoding="utf-8"))
ledger = Path(tempfile.mkdtemp()) / "ledger"
publish_assessments(ledger, [Assessment.model_validate(i) for i in items])
out = Path(tempfile.mkdtemp()) / "site"
index = build_site(ledger, out)
print(sorted(p.relative_to(out).as_posix() for p in out.rglob("*")))

# %%
html = index.read_text(encoding="utf-8")
body = html[html.index("<body>") :]
print(body[:900])

# %% [markdown]
# The banner at the top appears because at least one entry is ILLUSTRATIVE or SYNTHETIC.
#
# ## Escaping
#
# Entry text is HTML-escaped. A hostile `building_id` is shown as text, not run:

# %%
from datetime import UTC, datetime

from koinon_schema import Provenance, Quantity

evil = Assessment(
    building_id="<script>alert(1)</script>",
    method_name="demo",
    method_version="0.1.0",
    inputs={"x": Provenance.MEASURED},
    results={"r": Quantity(value=1.0, unit="1", provenance=Provenance.MEASURED)},
    timestamp=datetime(2026, 1, 1, tzinfo=UTC),
)
l2 = Path(tempfile.mkdtemp()) / "ledger"
publish_assessments(l2, [evil])
o2 = Path(tempfile.mkdtemp()) / "site"
page = build_site(l2, o2).read_text(encoding="utf-8")
print("raw <script> in page:", "<script>alert(1)" in page)
print("escaped form in page:", "&lt;script&gt;alert(1)&lt;/script&gt;" in page)

# %% [markdown]
# With only MEASURED entries no banner is shown:

# %%
print("banner present:", 'provenance-banner">' in page)
