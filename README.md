# open-ledger

`open-ledger` provides an append-only, hash-chained file ledger for publishing selected `koinon-schema` assessments with explicit redaction and offline verification. It renders a static HTML publication site with provenance banners for synthetic or illustrative entries.

**What it does not do:** It does not publish records automatically without explicit selection, store unredacted source values inside redacted entries, or issue any structural or occupancy verdict.

## Quickstart

```bash
uv sync
uv run open-ledger publish examples/assessments.json --ids SCH-001 --ledger out/ledger
uv run open-ledger verify out/ledger
uv run open-ledger site out/ledger --out out/site
```

## Provenance Tags

Every published assessment carries one of five provenance tags:
- `MEASURED`
- `ASSUMED`
- `DEFAULT`
- `SYNTHETIC`
- `ILLUSTRATIVE`

The generated static site displays a prominent warning banner on any `SYNTHETIC` or `ILLUSTRATIVE` entry and on the index page whenever any entry is synthetic or illustrative.

## Independence

Nothing in this repository requires a Phylas product, Phylas account, or Phylas data. All ledger operations run locally and offline.
