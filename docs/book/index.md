# Tutorial book

Six notebooks, each executed on real runs of this package. Outputs are stored in the notebooks, so this site never runs code. Data are the SYNTHETIC/ILLUSTRATIVE records in `examples/` or synthetic ledgers built in the notebook. Hashes and timestamps differ on every run.

| Notebook | You will |
|---|---|
| [1. Your first ledger](01_first_ledger.ipynb) | publish two records, read the files, verify |
| [2. Tamper detection](02_tamper_detection.ipynb) | edit an entry, run a 72-case campaign, see which attacks pass |
| [3. Redaction and coarsening](03_redaction.ipynb) | withhold fields, byte-search the ledger, measure grid accuracy |
| [4. The static site](04_static_site.ipynb) | render HTML, check escaping and banners |
| [5. Provenance banners](05_provenance_banners.ipynb) | see how tags combine |
| [6. Cost](06_cost.ipynb) | time and disk against ledger length |

To rebuild them:

```bash
uv run --group figures --with nbformat --with nbclient --with ipykernel \
    python scripts/docs/build_notebooks.py
```
