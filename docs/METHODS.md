# Methods

- Entry hash: SHA-256 over the canonical JSON (sorted keys, compact separators) of the entry payload, which includes the previous entry's hash (`GENESIS` for the first). Source: Python `hashlib`; no constants from `sources/`.
- Location coarsening: latitude step in degrees = precision_m / 111000 (approximate metres per degree of latitude); longitude step = latitude step / cos(pole-ward edge of the latitude band), one whole ring where that reaches 360 degrees. ILLUSTRATIVE constant, not from a source file.
