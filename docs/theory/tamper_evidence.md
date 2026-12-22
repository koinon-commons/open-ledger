# Tamper evidence and its limits

## What `verify_ledger` establishes

For a directory with `head.json` and `entries/`, `verify_ledger` returns `ok=True` only if all of these hold:

1. the head count equals the number of entry files, and files `000000.json` to `NNNNNN.json` all exist and parse;
2. each stored `index` equals its position;
3. each `prev_hash` equals the previous `entry_hash` (`GENESIS` for the first);
4. each `assessment_hash` equals the nested assessment's own `content_hash`;
5. each `entry_hash` equals the recomputed hash;
6. the last `entry_hash` equals `head_hash`.

So the ledger is internally consistent: no entry was changed, removed, reordered or appended **without** also rewriting the dependent hashes and `head.json`.

## Measured: a 72-case campaign

`campaigns.tamper_campaign` applies 13 kinds of edit to each applicable entry of a 6-entry SYNTHETIC ledger (72 cases) and runs the shipped verifier.

![Tamper campaign matrix](../img/tamper_campaign.png)

*Figure. Green: rejected. Cell text: the entry the verifier named. Data: `docs/data/tamper_campaign.json`.*

All 72 cases were rejected. In 66 of them the verifier named the edited (or deleted) entry. The other 6 are count mismatches: for the 5 deleted entries before the last it names the last file in the range, and for the forged append it names the last real entry, because the count check fails before any link is walked. That is a reporting quirk, not a miss.

## What it does not establish

Two further experiments, also real runs, pass verification:

| Attack | `verify` says | Why |
|---|---|---|
| Delete the last entry and rewrite `head.json` to match | ok | The result is a valid shorter chain. |
| Edit entry 0, recompute every hash, rewrite `head.json` | ok | The result is a valid chain with a different head. |

Both are exposed only by comparing the head hash to a copy the attacker could not alter. This is the role of an external anchor: publish `head_hash` in a place with an independent history (a release note, a signed message, a transparency log) and compare. The [how-to](../howto/anchor_head.md) shows the procedure.

Other things the ledger does not provide:

* **Authenticity.** Nothing proves who wrote an entry. `signature_status` is a stub; no signature is created or checked.
* **Time.** The entry timestamp is the publisher's clock, not a trusted time source.
* **Truth of content.** A verified entry is the entry that was published. It says nothing about whether the assessment is correct. The ledger never issues a structural or occupancy verdict.

## Related designs

Append-only logs with externally checkable heads are used in certificate transparency (RFC 6962), which uses Merkle trees to allow efficient inclusion and consistency proofs. This package uses a linear chain, so there are no inclusion proofs shorter than the whole chain. Bayer, Haber and Stornetta (1993) discuss combining chaining with tree structures for efficiency.
