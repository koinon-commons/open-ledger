# Worked examples

Outputs below were captured from real runs on the SYNTHETIC/ILLUSTRATIVE files in `examples/`. The scripts `examples/01_publish_verify.py`, `02_tamper_demo.py` and `03_redact_and_coarsen.py` run each scenario end to end and are executed by the test suite.

## Publish, verify, build the site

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

## Detect a tampered entry

```bash
uv run python examples/02_tamper_demo.py
```

```text
before: True
after:  False 000002.json
```

On the command line the same edit gives exit code 1 and a message beginning `VERIFY FAILED (000002.json): Corrupted entry 000002.json: ...content_hash does not match assessment contents`, because `koinon-schema` rejects an assessment whose content no longer matches its hash while the entry is being parsed. If you edit only the entry's own fields (for example the redaction list), the message is `Entry hash mismatch`. The [timeline figure](gallery.md) shows how the verifier stops at the first failure, and [notebook 2](book/02_tamper_detection.ipynb) runs a 72-case campaign.

## Redact and coarsen

```bash
uv run python examples/03_redact_and_coarsen.py
```

```text
labels: ['withheld_result:private']
withheld value present: False
coarsened: 45.522523 -122.679547 1000.0 ['coarsened_location:1000.0m']
```

## Python API

```python example
import tempfile
from pathlib import Path
from open_ledger import verify_ledger
import sys

sys.path.insert(0, "scripts/figures")
import campaigns

d = campaigns.make_ledger(3)
result = verify_ledger(d)
print(result.ok, result.entries_checked, result.failed_entry)
```

`VerifyResult(ok=True, entries_checked=3, error=None, failed_entry=None)`.
