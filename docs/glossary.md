# Glossary

**Anchor.** A copy of the head hash stored where the ledger operator cannot silently change it.

**Append-only.** New entries are added at the end; existing entries are never modified through the API.

**Assessment.** A `koinon_schema.Assessment`: a versioned, seeded record of results with units, uncertainty and provenance.

**Canonical JSON.** A fixed serialisation (sorted keys, no whitespace, ASCII escapes) so equal content hashes equally.

**Content hash.** SHA-256 of an assessment's fields except itself; computed by `koinon-schema`.

**Entry hash.** SHA-256 of an entry's canonical JSON excluding the field `entry_hash`.

**Genesis.** The literal `GENESIS`, used as the previous hash of entry 0.

**Head.** The last entry's hash plus the entry count, stored in `head.json`.

**Provenance.** Tag for where a value came from: MEASURED, ASSUMED, DEFAULT, ILLUSTRATIVE or SYNTHETIC.

**Redaction.** Removing a field before publication and recording only a label.

**Tamper evidence.** The property that changes are detectable, as opposed to prevented.
