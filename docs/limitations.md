# Limitations and honesty

What this package is not, and where it is weaker than it may look.

## Security properties

* **No authenticity.** Signing is a stub. Anyone can write any entry.
* **No protection against a consistent rewrite or tail rollback.** Measured: both pass `verify` ([details](theory/tamper_evidence.md)). Anchor the head externally.
* **Timestamps are not trusted.** They come from the publisher's clock.
* **No locking.** Concurrent writers can corrupt a ledger.
* **Withheld key names are public.** Labels carry the key.

## Behaviour that may surprise

* **Deleted entries are reported at the end of the range**, not at the deleted file, because the count check fails first.
* **East-west coarsening is finer than requested away from the equator.** The grid uses one degree-to-metre factor for both axes, and `precision_m` on the result is `max(original, target)`. Measured in [theory](theory/redaction.md).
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
