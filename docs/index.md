# open-ledger

**Append-only, hash-chained ledger of building assessments, with explicit redaction and offline verification.**

<p align="center"><img src="img/ledger_demo.gif" alt="SYNTHETIC demo: entries append, then a tampered entry breaks verification" width="90%"></p>

*Figure: SYNTHETIC data. Entries append; editing entry 2 makes verification fail at that entry.*

`open-ledger` publishes chosen `koinon-schema` assessments to a plain-file ledger in which every entry commits to the one before it. `verify` recomputes every hash offline and names the first entry that fails. A static HTML site shows the entries, with a provenance banner on anything SYNTHETIC or ILLUSTRATIVE.

It is deliberately small: about 480 lines of Python, no network, no database, no signing. It does not publish anything you have not named, does not store withheld values, and never issues a structural or occupancy verdict.

## Start here

* [Getting started](getting-started.md): install and run in a minute.
* [Tutorial book](book/index.md): six executed notebooks.
* [Theory](theory/index.md): the equations, a 72-case tamper campaign, and the attacks that still pass.
* [How-to guides](howto/index.md) and [API reference](reference.md).
* [Limitations](limitations.md): read this before relying on it.

## Measured, not asserted

| Claim | Evidence |
|---|---|
| 72 of 72 tamper cases rejected | [campaign](theory/tamper_evidence.md) |
| Rollback and consistent rewrite pass verification | [notebook 2](book/02_tamper_detection.ipynb) |
| One flipped input bit changes about 128 of 256 digest bits | [hash chain](theory/hash_chain.md) |
| East-west coarsening step scales with 1/cos(latitude) | [redaction](theory/redaction.md) |

All figures come from scripts in `scripts/figures/` run on SYNTHETIC ledgers.
