# open-ledger

**Append-only, hash-chained ledger of building assessments, with explicit redaction and offline verification.**

[![CI](https://github.com/koinon-commons/open-ledger/actions/workflows/ci.yml/badge.svg)](https://github.com/koinon-commons/open-ledger/actions/workflows/ci.yml)
[![Docs](https://github.com/koinon-commons/open-ledger/actions/workflows/docs.yml/badge.svg)](https://koinon-commons.github.io/open-ledger/)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![pydantic v2](https://img.shields.io/badge/pydantic-v2-informational)
![Status: alpha](https://img.shields.io/badge/status-alpha-orange)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-informational)](https://docs.astral.sh/ruff/)

Documentation: **https://koinon-commons.github.io/open-ledger/** (tutorial book, theory, how-to guides, API reference, gallery, FAQ, limitations)

<p align="center">
  <img src="docs/img/ledger_demo.gif" alt="SYNTHETIC demo: entries append, then a tampered entry breaks verification" width="95%">
  <br><em>SYNTHETIC data. Entries append; editing entry 2 makes verification fail at that entry.</em>
</p>

## Why and what

Published assessments are only useful if readers can tell that a record has not been edited since it was published, and if the publisher can hold back what must not be released. `open-ledger` writes chosen `koinon-schema` assessments to a plain-file ledger in which every entry stores the hash of the one before it. `verify` recomputes every hash offline and names the first entry that fails. A static HTML site renders the entries and puts a provenance banner on anything SYNTHETIC or ILLUSTRATIVE.

**What it does not do:** it does not publish records automatically without explicit selection, store unredacted source values inside redacted entries, sign anything (signing is a documented stub), or issue any structural or occupancy verdict. A passing `verify` proves internal consistency, not authenticity: see [Limitations](https://koinon-commons.github.io/open-ledger/limitations/).

## Install

This repository depends on `koinon-schema` through a path dependency (`../koinon-schema`), so the two repositories must be cloned side by side:

```bash
git clone https://github.com/koinon-commons/koinon-schema
git clone https://github.com/koinon-commons/open-ledger
cd open-ledger
uv sync
```

## Quickstart (runs as written)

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

The same from Python:

```python
from pathlib import Path
from open_ledger import publish_assessments, verify_ledger

publish_assessments(Path("out/ledger"), assessments)  # list of koinon_schema.Assessment
print(verify_ledger(Path("out/ledger")))
```

Runnable scripts are in [`examples/`](examples/): `01_publish_verify.py`, `02_tamper_demo.py`, `03_redact_and_coarsen.py`.

## Gallery

Every figure comes from a real run of this package on SYNTHETIC data, produced by `scripts/figures/make_figures.py` and `scripts/figures/make_more_figures.py`. The data behind the measurement figures is in `docs/data/`. Captions with parameters are in the [gallery page](https://koinon-commons.github.io/open-ledger/gallery/).

<p align="center">
  <img src="docs/img/chain_structure.svg" alt="Chain structure (SYNTHETIC)" width="95%">
  <img src="docs/img/tamper_detection.png" alt="Tamper detection before and after (SYNTHETIC)" width="95%">
  <img src="docs/img/tamper_campaign.png" alt="72-case tamper campaign (SYNTHETIC)" width="70%">
  <img src="docs/img/coarsening_latitude.png" alt="Coarsening displacement vs latitude (SYNTHETIC points)" width="70%">
  <img src="docs/img/avalanche.png" alt="SHA-256 avalanche on one entry (SYNTHETIC)" width="55%">
</p>

## Package layout

| Module | Public names | Role |
|---|---|---|
| `open_ledger.ledger` | `LedgerEntry`, `VerifyResult`, `publish_assessments`, `load_entries`, `verify_ledger` | Chain, append, verify |
| `open_ledger.redact` | `redact_assessment`, `coarsen_location` | Withhold fields, coarsen locations before publication |
| `open_ledger.site` | `build_site` | Static HTML with provenance banners |
| `open_ledger.cli` | `main` (`open-ledger` command) | `publish`, `verify`, `site` |

## Documentation

| Section | Contents |
|---|---|
| [Tutorial book](https://koinon-commons.github.io/open-ledger/book/) | 6 notebooks executed on real runs |
| [Theory](https://koinon-commons.github.io/open-ledger/theory/) | Hash chain, canonical JSON, tamper evidence and its limits, redaction accuracy, provenance, references |
| [How-to guides](https://koinon-commons.github.io/open-ledger/howto/) | Publish a subset, withhold, coarsen, verify in CI, anchor the head hash, host the site |
| [API reference](https://koinon-commons.github.io/open-ledger/reference/) | Every public name, from docstrings |
| Reference pages | Architecture, file formats, FAQ, glossary, changelog, limitations |

## Verification method

Each entry hash is SHA-256 over canonical JSON that includes the previous entry hash. `verify` recomputes every hash, checks indices, links and the head pointer, and names the first failing entry. Measured on SYNTHETIC ledgers with the shipped verifier:

* a 72-case tamper campaign (13 kinds of edit on a 6-entry ledger) is rejected 72 of 72 times;
* two attacks pass: dropping the last entry while rewriting `head.json`, and rewriting every hash after an edit. Both are exposed only by comparing the head hash with an independent copy;
* one flipped input bit changes 128.2 of 256 digest bits on average (2000 trials).

Tests include acceptance tests L1 to L5, run in CI with ruff, pyright and a licence gate. See [Theory](https://koinon-commons.github.io/open-ledger/theory/).

## Status

| Item | State (2026-12-22) |
|---|---|
| Hash chain, publish, verify | Implemented, tested |
| Redaction, coarsening | Implemented, tested (grid is about the requested size in both directions at any latitude; see limitations) |
| Static site | Implemented, tested (escaping, banners, no scripts) |
| Signing | Stub only |
| Concurrency control | None; one writer at a time |
| Release | v0.1.1, alpha |

## Provenance tags

Every published assessment carries one of five provenance tags: `MEASURED`, `ASSUMED`, `DEFAULT`, `SYNTHETIC`, `ILLUSTRATIVE`. The generated static site displays a prominent banner on any `SYNTHETIC` or `ILLUSTRATIVE` entry and on the index page whenever any entry is synthetic or illustrative. Example data in this repository is illustrative.

## Independence

Nothing in this repository requires a Phylas product, Phylas account, or Phylas data. All ledger operations run locally and offline.

## Repository map

| Path | Contents |
|---|---|
| `src/open_ledger/` | Package: `ledger.py`, `redact.py`, `site.py`, `cli.py` |
| `tests/` | Unit, CLI, site, campaign, example and documentation tests, plus acceptance tests L1 to L5 |
| `docs/` | Documentation source (`book/` notebooks, `theory/`, `howto/`, `img/`, `data/`) |
| `examples/` | Illustrative assessments and runnable scripts |
| `scripts/figures/` | Figure and measurement scripts (`campaigns.py` holds the experiments) |
| `scripts/docs/` | Notebook sources and builder |
| `scripts/` | `gate.py` (acceptance gate), `license_gate.py` (licence check) |
| `sources/` | Place for user-supplied source files (none required) |
| `CHANGELOG.md`, `SECURITY.md`, `CITATION.cff` | Release notes, vulnerability reporting, citation metadata |

## Reproduce the docs

```bash
uv sync --group figures
uv run --group figures python scripts/figures/make_figures.py
uv run --group figures python scripts/figures/make_more_figures.py
uv run --group figures --with nbformat --with nbclient --with ipykernel python scripts/docs/build_notebooks.py
uvx --with mkdocs-material --with "mkdocstrings[python]" --with mkdocs-jupyter mkdocs build --strict
```

## Licence

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
