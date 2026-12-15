# Worked examples

Outputs below were captured from real runs on the SYNTHETIC/ILLUSTRATIVE files in `examples/`.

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

Edit any field in `out/ledger/entries/000000.json` (here, the redaction list) and verify again:

```text
VERIFY FAILED (000000.json): Entry hash mismatch in 000000.json.
```

The command exits with code 1. The verifier names the first failing entry, as in the [timeline figure](gallery.md).

## Python API

```python
from pathlib import Path
from open_ledger.ledger import publish_assessments, verify_ledger

publish_assessments(Path("out/ledger"), assessments)  # list of koinon_schema.Assessment
result = verify_ledger(Path("out/ledger"))
print(result.ok, result.entries_checked, result.failed_entry)
```

## Redaction

`open-ledger publish ... --withhold-results KEY` drops result keys before publishing and records only the label `withheld_result:KEY`, never the value. See [Redaction](redact.md).
