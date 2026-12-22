"""Build and execute the tutorial notebooks in docs/book/ from percent-format sources.

Run from the repository root:

    uv run --group figures --with nbformat --with nbclient --with ipykernel \
        python scripts/docs/build_notebooks.py

Sources live in scripts/docs/notebooks/*.py (``# %%`` code cells, ``# %% [markdown]`` text
cells). Each is executed in a fresh kernel with the repository root as working directory and
the outputs are stored in the committed .ipynb, so the docs site never executes code.
"""

from __future__ import annotations

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "scripts" / "docs" / "notebooks"
OUT = ROOT / "docs" / "book"


def parse(text: str) -> list:
    """Split a percent-format script into nbformat cells."""
    cells, kind, buf = [], None, []

    def flush() -> None:
        if kind is None:
            return
        body = "\n".join(buf).strip("\n")
        if not body:
            return
        if kind == "markdown":
            lines = [ln[2:] if ln.startswith("# ") else ln.lstrip("#") for ln in body.split("\n")]
            cells.append(nbformat.v4.new_markdown_cell("\n".join(lines)))
        else:
            cells.append(nbformat.v4.new_code_cell(body))

    for line in text.split("\n"):
        if line.startswith("# %%"):
            flush()
            kind = "markdown" if "[markdown]" in line else "code"
            buf = []
        else:
            buf.append(line)
    flush()
    return cells


def main() -> int:
    only = set(sys.argv[1:])
    for src in sorted(SRC.glob("*.py")):
        if only and src.stem not in only:
            continue
        nb = nbformat.v4.new_notebook()
        nb.cells = parse(src.read_text(encoding="utf-8"))
        nb.metadata["kernelspec"] = {
            "name": "python3",
            "display_name": "Python 3",
            "language": "python",
        }
        client = NotebookClient(
            nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}
        )
        client.execute()
        for i, cell in enumerate(nb.cells):
            cell["id"] = f"cell-{i:02d}"  # deterministic ids keep diffs small
        nbformat.write(nb, OUT / f"{src.stem}.ipynb")
        print("wrote", OUT / f"{src.stem}.ipynb")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
