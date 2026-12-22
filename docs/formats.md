# File formats

## `head.json`

```json
{
  "count": 2,
  "head_hash": "<64 hex characters: entry_hash of the last entry>"
}
```

An empty or missing head means a new ledger (`count` 0, previous hash `GENESIS`).

## `entries/NNNNNN.json`

Six-digit zero-padded index. Fields (see `LedgerEntry`):

| Field | Type | Meaning |
|---|---|---|
| `index` | int >= 0 | Position; must equal the file number |
| `timestamp` | ISO 8601 datetime | When the entry was appended |
| `prev_hash` | str | Previous `entry_hash`, or `GENESIS` |
| `assessment_hash` | str | Copy of the assessment's `content_hash` |
| `assessment` | object | A `koinon_schema.Assessment` |
| `redactions` | list of str | Labels such as `withheld_result:KEY` |
| `signature_status` | str | `unsigned` or `signed-stub:<id>` |
| `entry_hash` | str | SHA-256 over all other fields, canonical JSON |

## Redaction labels

| Label | Written by |
|---|---|
| `withheld_result:KEY` | `redact_assessment(withhold_results=[KEY])` |
| `withheld_input:KEY` | `redact_assessment(withhold_inputs=[KEY])` |
| `stripped_source_note:KEY` | `redact_assessment(strip_source_notes=True)` when the result had a note |
| `coarsened_location:<m>m` | `coarsen_location` |

## Exit codes of the CLI

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | `verify` failed |
| 2 | `publish` had no `--ids` or none matched |
