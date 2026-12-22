# Hash chain

## Definition

Let $B_i$ be the body of entry $i$: its index, timestamp, assessment, assessment hash, redaction labels and signature status. Let $p_i$ be the pointer to the previous entry. The entry hash is

$$
h_i = \operatorname{SHA\text{-}256}\bigl(\operatorname{canon}(B_i,\, p_i)\bigr),
\qquad p_0 = \texttt{GENESIS},\quad p_i = h_{i-1}\ (i \ge 1),
$$

where $\operatorname{canon}$ is the [canonical JSON](canonical_json.md) encoding. The code is `LedgerEntry.compute_entry_hash`: it dumps every field except `entry_hash` (which includes `prev_hash`) and hashes the canonical text. `head.json` stores the count $n$ and $h_{n-1}$.

SHA-256 is specified in FIPS 180-4 ([references](references.md)). The design of chaining each record to the digest of the previous one follows the time-stamping construction of Haber and Stornetta (1991).

## Why an edit propagates

Suppose an attacker changes any field of entry $k$ and leaves the rest alone. Then either the stored $h_k$ no longer equals the recomputed hash of $B_k$, or, if $h_k$ is also rewritten, entry $k+1$ still stores the old $h_k$ in its $p_{k+1}$. Making all links consistent again requires recomputing $h_k, h_{k+1}, \dots, h_{n-1}$ and the head. That is cheap for someone who controls the directory, which is why the head hash must be anchored elsewhere ([Tamper evidence](tamper_evidence.md)).

## Avalanche behaviour, measured

A good hash changes about half of its output bits when one input bit flips. We flipped one pseudo-random bit of the canonical text of a real ledger entry, 2000 times (seed 0), and counted differing digest bits.

![Avalanche histogram](../img/avalanche.png)

*Figure. SYNTHETIC entry, real SHA-256. The distribution is centred near 128 of 256 bits, as expected. Data: `docs/data/avalanche.json`; script: `scripts/figures/make_more_figures.py`.*

This is a sanity check of the standard primitive on our inputs, not a security proof.

## Cost

Verification reads and hashes each entry once, so the work is linear in $n$ by inspection. Measured timings are on the [cost page of the book](../book/06_cost.ipynb); on the machine used they are dominated by file-system effects and are only indicative.

![Scaling](../img/scaling.png)

*Figure. One run per size on the machine named in the figure footer and in `docs/data/scaling.json`; warm verification is the median of 5 passes. The first verification of freshly written files was 10 to 100 times slower than warm passes on this Windows machine, and the timings are noisy. Treat them as indicative, not as a benchmark.*

## What is not in the chain

The chain covers the bytes of each entry. It does not cover `head.json` itself (that file is checked against the last entry, not the reverse) or any file outside `entries/` and `head.json`.
