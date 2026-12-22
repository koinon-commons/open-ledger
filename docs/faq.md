# FAQ

**Is this a blockchain?** No. It is a single-writer file log with a hash chain. There is no network, consensus or tokens.

**Does a passing `verify` mean the data are correct?** No. It means the files are internally consistent. See [Tamper evidence](theory/tamper_evidence.md).

**Can someone with write access to the directory rewrite history?** Yes, consistently, and `verify` will pass. Compare the head hash with an [anchor](howto/anchor_head.md).

**Are entries signed?** No. `--signing-key-id` only writes `signed-stub:<id>`. No signature is made or checked.

**Why do two publishes of the same assessment give different entry hashes?** The entry timestamp is the time of appending, and it is part of the hash.

**Can I remove an entry?** Not through the API. Deleting a file makes `verify` fail. To retract content, publish a new redacted entry; the old one remains in the history.

**Does the site check the chain?** No. Run `verify` first.

**Does it decide whether a building is safe?** No. The package never issues a structural or occupancy verdict, and a test checks the source for verdict wording.

**Is the data in `examples/` real?** No. It is ILLUSTRATIVE and SYNTHETIC. Every figure on this site is labelled with its data provenance.

**Why does `koinon-schema` have to be next to the repository?** It is a path dependency in `pyproject.toml`.
