# Architecture

```mermaid
flowchart LR
    A[Assessment records<br/>koinon-schema] --> R[redact_assessment<br/>optional]
    R --> P[publish_assessments]
    A --> P
    P --> D[(ledger directory<br/>head.json + entries/)]
    D --> V[verify_ledger]
    D --> S[build_site]
    S --> H[static HTML]
    C[CLI] --> P
    C --> V
    C --> S
```

## Modules

| Module | Responsibility | Depends on |
|---|---|---|
| `open_ledger.ledger` | Entry model, canonical hashing, append, load, verify | `koinon_schema`, `pydantic` |
| `open_ledger.redact` | Remove fields, strip notes, coarsen locations before publication | `koinon_schema` |
| `open_ledger.site` | Render entries and index as static HTML with provenance banners | `ledger`, `koinon_schema` |
| `open_ledger.cli` | `publish`, `verify`, `site` subcommands | all of the above |

The package has no global state, no network access and no database. All state is the ledger directory.

## Layout on disk

```text
ledger/
  head.json            count and hash of the last entry
  entries/
    000000.json        first entry, prev_hash = "GENESIS"
    000001.json
    ...
```

See [File formats](formats.md) for fields.

## Design choices

* **One file per entry.** Appending touches one new file and `head.json`; tampering shows up as a changed file in version control.
* **Head file.** Records the count and last hash so that tail truncation is detected by `verify` unless `head.json` is rewritten too.
* **Verifier reads, never repairs.** `verify_ledger` never modifies the ledger.
* **Signing is a stub.** No cryptography is implemented here; adding it was left out rather than writing custom cryptography. The `signature_status` field records an intended key id only.
* **No verdicts.** A test (`tests/test_no_verdicts.py`) checks that the source contains no structural or occupancy verdict wording.

## Concurrency

`publish_assessments` reads `head.json`, writes entries, then writes `head.json`. There is no lock. Two concurrent publishers to the same directory can corrupt it, and `verify` will report the damage. Use one writer at a time.
