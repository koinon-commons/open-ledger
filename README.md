# open-ledger

[![CI](https://github.com/koinon-commons/open-ledger/actions/workflows/ci.yml/badge.svg)](https://github.com/koinon-commons/open-ledger/actions/workflows/ci.yml)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-informational)](https://docs.astral.sh/ruff/)
![Status: alpha](https://img.shields.io/badge/status-alpha-orange)

`open-ledger` provides an append-only, hash-chained file ledger for publishing selected `koinon-schema` assessments with explicit redaction and offline verification. It renders a static HTML publication site with provenance banners for synthetic or illustrative entries.

**What it does not do:** It does not publish records automatically without explicit selection, store unredacted source values inside redacted entries, or issue any structural or occupancy verdict.

## Install

This repository depends on `koinon-schema` through a path dependency (`../koinon-schema`), so the two repositories must be cloned side by side:

```bash
git clone https://github.com/koinon-commons/koinon-schema
git clone https://github.com/koinon-commons/open-ledger
cd open-ledger
uv sync
```

The resulting layout is `koinon-schema/` and `open-ledger/` in the same parent folder.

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

## Repository map

| Path | Contents |
|---|---|
| `src/open_ledger/` | Package: `ledger.py` (chain, publish, verify), `redact.py`, `site.py`, `cli.py` |
| `tests/` | Unit tests and acceptance tests L1 to L5 |
| `docs/` | Documentation pages, methods, decisions, dependencies, open source needs |
| `scripts/` | `gate.py` (acceptance gate) and `license_gate.py` (licence check) |
| `examples/` | Illustrative assessments used by the quickstart |
| `sources/` | Place for user-supplied source files (none required) |
| `CHANGELOG.md` | Release notes |
| `SECURITY.md` | How to report a vulnerability and what is in scope |
| `CITATION.cff` | Citation metadata |
