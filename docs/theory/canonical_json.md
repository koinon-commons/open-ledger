# Canonical JSON

Two programs that serialise the same record must produce the same bytes, or the hash will differ for no real reason. `open-ledger` and `koinon-schema` both use the same recipe:

```python
json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
```

* `sort_keys=True` removes dependence on dictionary insertion order.
* `separators=(",", ":")` removes whitespace.
* `ensure_ascii=True` escapes all non-ASCII characters, so the byte string is pure ASCII before it is encoded as UTF-8.

The payload is `model_dump(mode="json")` of a pydantic model, so datetimes become ISO strings and enums become their values.

## Relation to RFC 8785

RFC 8785 defines the JSON Canonicalization Scheme (JCS). The recipe above is **not** JCS. In particular, JCS prescribes its own number serialisation (ECMAScript style) and does not escape non-ASCII characters, whereas this code relies on Python's `json` module for numbers and escapes them. Hashes made here are therefore not interoperable with a JCS implementation. Within Python and the same major version of `json`, they are stable.

## Consequences

* A reader in another language must reimplement this recipe exactly, including how floats print. Python prints the shortest string that round-trips (for example `0.012`).
* Changing a library default (for example the float repr) would change hashes. The test suite pins verification of freshly written ledgers, not historical ones, so this is a known fragility. See [Limitations](../limitations.md).
