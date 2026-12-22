# Theory

The ledger rests on a small amount of mathematics: a collision-resistant hash applied to a canonical serialisation, chained so that each entry commits to its predecessor. These pages state exactly what is computed, what that proves, and what it does not.

| Page | Question it answers |
|---|---|
| [Hash chain](hash_chain.md) | What is `entry_hash`, and why does one edit break everything after it? |
| [Canonical JSON](canonical_json.md) | Why do equal records always hash the same? |
| [Tamper evidence and its limits](tamper_evidence.md) | What does `verify` prove, and which attacks pass it? |
| [Redaction and coarsening](redaction.md) | What is removed, what is still visible, and how accurate is the coarsening grid? |
| [Provenance](provenance.md) | How do tags propagate, and when does the site show a banner? |
| [References](references.md) | Sources for the standards and papers cited here. |

Measurements quoted in these pages come from real runs of the shipped code on SYNTHETIC ledgers. They are reproducible with `scripts/figures/make_more_figures.py`.
