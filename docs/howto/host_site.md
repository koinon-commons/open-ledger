# Publish the static site

```bash
uv run open-ledger site out/ledger --out out/site
```

The output is `index.html` plus `entries/NNNNNN.html`, with inline CSS and no scripts, fonts or network requests. Serve the directory from any static host, or open it from disk.

* `build_site` does not verify the chain. Run `open-ledger verify` first and publish only if it passes.
* Every value from an entry is HTML-escaped.
* The site shows each result's value to 5 decimals, its unit and provenance, plus the entry hash and previous hash. It does not show inputs or intervals.
* A banner appears on any entry whose provenance is SYNTHETIC or ILLUSTRATIVE, and on the index if any entry needs one.
