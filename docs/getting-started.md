# Getting started

## Install

`open-ledger` depends on `koinon-schema` through a path dependency, so clone the two repositories side by side:

```bash
git clone https://github.com/koinon-commons/koinon-schema
git clone https://github.com/koinon-commons/open-ledger
cd open-ledger
uv sync
```

Python 3.12 or newer is required. The only runtime dependencies are `koinon-schema` and `pydantic` v2. The package works offline.

## Publish, verify, render

`examples/assessments.json` holds two ILLUSTRATIVE/SYNTHETIC records (`SCH-001`, `SCH-002`).

```bash
uv run open-ledger publish examples/assessments.json --ids SCH-001 SCH-002 --ledger out/ledger
uv run open-ledger verify out/ledger
uv run open-ledger site out/ledger --out out/site
```

```text
Published 2 entries to out/ledger
VERIFIED: 2 entries.
Built site: out/site/index.html
```

`--ids` is mandatory: there is no publish-all. Open `out/site/index.html` in a browser; it needs no server.

## The same in Python

```python example
import tempfile
from pathlib import Path

from koinon_schema import Assessment

from open_ledger import build_site, publish_assessments, verify_ledger

import json

items = json.loads(Path("examples/assessments.json").read_text(encoding="utf-8"))
assessments = [Assessment.model_validate(i) for i in items]
root = Path(tempfile.mkdtemp())
publish_assessments(root / "ledger", assessments)
result = verify_ledger(root / "ledger")
assert result.ok and result.entries_checked == 2
build_site(root / "ledger", root / "site")
```

## Where to go next

* Learn by running: the [tutorial book](book/index.md).
* Understand the guarantee: [Theory](theory/index.md) and [Limitations](limitations.md).
* Do a specific task: [How-to guides](howto/index.md).
* Look something up: the [API reference](reference.md), [file formats](formats.md), [glossary](glossary.md), [FAQ](faq.md).
