# Dependencies

- `koinon-schema` (Apache-2.0): Shared `Assessment`, `Building`, `Quantity`, and `Provenance` models.
- `pydantic` (MIT): Ledger entry validation and serialization.
- `mkdocs-material` (MIT): CI-only. Builds the documentation site in the docs workflow; not a project dependency and not installed by `uv sync`.
- `matplotlib` (PSF-style licence) and `pillow` (HPND): figures dependency group only (`uv sync --group figures`); used by `scripts/figures/make_figures.py`, not by the package.
