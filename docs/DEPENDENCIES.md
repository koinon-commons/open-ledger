# Dependencies

- `koinon-schema` (Apache-2.0): Shared `Assessment`, `Building`, `Quantity`, and `Provenance` models.
- `pydantic` (MIT): Ledger entry validation and serialization.
- `mkdocs-material` (MIT): CI-only. Builds the documentation site in the docs workflow; not a project dependency and not installed by `uv sync`.
- `matplotlib` (PSF-style licence) and `pillow` (HPND): figures dependency group only (`uv sync --group figures`); used by `scripts/figures/make_figures.py`, not by the package.
- `mkdocstrings` and `mkdocstrings-python` (ISC): CI-only. Generate the API reference from docstrings in the docs workflow.
- `mkdocs-jupyter` (Apache-2.0): CI-only. Renders the committed, pre-executed notebooks in `docs/book/`.
- `nbformat`, `nbclient`, `ipykernel` (BSD-3-Clause): used only by `scripts/docs/build_notebooks.py` via `uv run --with`; not installed by `uv sync`.
- `numpy` (BSD-3-Clause): pulled in by `matplotlib` in the figures group; used by `scripts/figures/make_more_figures.py`.
