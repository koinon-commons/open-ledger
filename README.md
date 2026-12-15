# open-ledger

**Append-only, hash-chained ledger of building assessments, with explicit redaction and offline verification.**

[![CI](https://github.com/koinon-commons/open-ledger/actions/workflows/ci.yml/badge.svg)](https://github.com/koinon-commons/open-ledger/actions/workflows/ci.yml)
[![Docs](https://github.com/koinon-commons/open-ledger/actions/workflows/docs.yml/badge.svg)](https://koinon-commons.github.io/open-ledger/)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![pydantic v2](https://img.shields.io/badge/pydantic-v2-informational)
![Status: alpha](https://img.shields.io/badge/status-alpha-orange)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-informational)](https://docs.astral.sh/ruff/)

Documentation: **https://koinon-commons.github.io/open-ledger/**

<p align="center">
  <img src="docs/img/ledger_demo.gif" alt="SYNTHETIC demo: entries append, then a tampered entry breaks verification" width="95%">
  <br><em>SYNTHETIC data. Entries append; editing entry 2 makes verification fail at that entry.</em>
</p>

`open-ledger` provides an append-only, hash-chained file ledger for publishing selected `koinon-schema` assessments with explicit redaction and offline verification. It renders a static HTML publication site with provenance banners for synthetic or illustrative entries.

**What it does not do:** It does not publish records automatically without explicit selection, store unredacted source values inside redacted entries, or issue any structural or occupancy verdict.

## Gallery

All figures come from real runs of this package on SYNTHETIC data (`scripts/figures/make_figures.py`).

<p align="center">
  <img src="docs/img/chain_structure.svg" alt="Chain structure (SYNTHETIC)" width="95%">
  <img src="docs/img/tamper_detection.png" alt="Tamper detection before and after (SYNTHETIC)" width="95%">
  <img src="docs/img/verification_timeline.png" alt="Verification timeline (SYNTHETIC)" width="70%">
</p>

## Install

This repository depends on `koinon-schema` through a path dependency (`../koinon-schema`), so the two repositories must be cloned side by side:

```bash
git clone https://github.com/koinon-commons/koinon-schema
git clone https://github.com/koinon-commons/open-ledger
cd open-ledger
uv sync
```

The resulting layout is `koinon-schema/` and `open-ledger/` in the same parent folder.

## Quickstart (runs as written)

```bash
uv sync
uv run open-ledger publish examples/assessments.json --ids SCH-001 --ledger out/ledger
uv run open-ledger verify out/ledger
uv run open-ledger site out/ledger --out out/site
```

## Verification method

Each entry hash is SHA-256 over canonical JSON that includes the previous entry hash. `verify` recomputes every hash, checks indices, links and the head pointer, and names the first failing entry. Tests include acceptance tests L1 to L5, run in CI with ruff, pyright and a licence gate. See [Theory](https://koinon-commons.github.io/open-ledger/theory/).

## Status

| Item | State (2026-12-15) |
|---|---|
| Hash chain, publish, verify | Implemented, tested |
| Redaction | Implemented, tested |
| Static site | Implemented |
| Signing | Stub only |
| Release | v0.1.0, alpha |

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

## Licence

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
