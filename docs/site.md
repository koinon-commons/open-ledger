# open_ledger.site

Render the ledger as static, offline HTML. Any SYNTHETIC or ILLUSTRATIVE entry shows a banner, and so does the index page. See [How to publish the static site](howto/host_site.md) and the [site notebook](book/04_static_site.ipynb).

Inputs: ledger directory, output directory. Output: path to `index.html`.

```python example
import json
import tempfile
from pathlib import Path
from koinon_schema import Assessment
from open_ledger import build_site, publish_assessments

items = json.loads(Path("examples/assessments.json").read_text(encoding="utf-8"))
d = Path(tempfile.mkdtemp())
publish_assessments(d / "ledger", [Assessment.model_validate(i) for i in items])
index = build_site(d / "ledger", d / "site")
text = index.read_text(encoding="utf-8")
assert "provenance-banner" in text and (d / "site" / "entries" / "000001.html").exists()
```

## Reference

::: open_ledger.site
    options:
      members:
        - build_site
