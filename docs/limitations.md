# Limitations and honesty

What this package is not, and where it is weaker than it may look.

## Security properties

* **No authenticity.** Signing is a stub. Anyone can write any entry.
* **No protection against a consistent rewrite or tail rollback.** Measured: both pass `verify` ([details](theory/tamper_evidence.md)). Anchor the head externally.
* **Timestamps are not trusted.** They come from the publisher's clock.
* **No locking.** Concurrent writers can corrupt a ledger.
* **Withheld key names are public.** Labels carry the key.

## Behaviour that may surprise

* **Several deletions are reported one at a time.** When entry files are missing, `verify` names the first missing file; any others show up after it is restored.
* **Coarsening cells are at least the requested size, not exactly it.** The east-west step is scaled by `cos(latitude)` using the pole-ward edge of the latitude band, so cells are slightly wider than requested elsewhere in the band, and at very high latitudes a band becomes a single ring with longitude 0. The 111 000 m per degree constant is an approximation. Measured in [theory](theory/redaction.md).
* **Canonical JSON is not RFC 8785.** Hashes are not interoperable with JCS tools, and they depend on Python's float formatting.
* **Verification is linear and re-reads everything.** No incremental check, no inclusion proofs. On the machine used for [the cost page](book/06_cost.ipynb) the first read of freshly written files was far slower than later passes (file-system effects), and the timings are noisy, so they are indicative only.
* **`build_site` does not verify** and shows only result values, units and provenance, not inputs or intervals.
* **`--withhold-inputs` is Python-only.**

## Data

* Everything in `examples/` and every figure is SYNTHETIC or ILLUSTRATIVE. No real building data is in this repository.
* The constant 111 000 m per degree is an ILLUSTRATIVE approximation without a source file.

## Scope

* Alpha software. API may change before 1.0.
* Not a database, not a registry service, not a verdict engine.
