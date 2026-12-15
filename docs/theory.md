# Theory

## Hash chain

Entry `i` has a body `B_i` (index, timestamp, assessment, redaction labels, signature status) and a pointer `p_i` to the previous entry. The entry hash is

```text
h_i = SHA-256( canonical_json( B_i, p_i ) ),   p_0 = "GENESIS",   p_i = h_(i-1)
```

`canonical_json` uses sorted keys, compact separators and ASCII escaping, so equal content always hashes the same. The ledger head (`head.json`) records the entry count and `h_(n-1)`.

## What verification checks

`verify_ledger` walks entries `0..n-1` and, in order, checks:

1. head count equals the number of files, and every file `NNNNNN.json` exists and parses;
2. stored `index` equals position;
3. `prev_hash` equals the previous entry hash (`GENESIS` first);
4. `assessment_hash` equals the assessment's own content hash;
5. `entry_hash` equals the recomputed hash;
6. the last hash equals `head_hash`.

It reports the first failing entry. Because each hash covers the previous one, changing entry `k` breaks entry `k` and invalidates every later link unless all later hashes are recomputed.

## Limits

A hash chain gives tamper evidence, not authenticity. Someone who controls the whole directory can rebuild a consistent chain, so the head hash should be published somewhere independent. Signing is a documented stub (`signature_status`). Nothing in the ledger issues a structural or occupancy verdict. Provenance tags (`MEASURED`, `ASSUMED`, `DEFAULT`, `SYNTHETIC`, `ILLUSTRATIVE`) are carried through and shown as banners on the generated site.

## References

- FIPS 180-4, Secure Hash Standard (SHA-256), NIST, 2015.
- Haber, S. and Stornetta, W. S., "How to time-stamp a digital document", Journal of Cryptology 3, 99-111, 1991.
- Merkle, R. C., "A digital signature based on a conventional encryption function", CRYPTO 1987.
