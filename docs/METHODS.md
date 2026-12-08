# Methods

- Entry hash: SHA-256 over the canonical JSON (sorted keys, compact separators) of the entry payload, which includes the previous entry's hash (`GENESIS` for the first). Source: Python `hashlib`; no constants from `sources/`.
- Location coarsening: step in degrees = precision_m / 111000 (approximate metres per degree of latitude). ILLUSTRATIVE constant, not from a source file.
