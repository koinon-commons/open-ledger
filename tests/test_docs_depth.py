"""Documentation quality: docstrings, navigation, notebooks, prose rules."""

from __future__ import annotations

import inspect
import json
import re
from pathlib import Path

import open_ledger
from open_ledger import cli, ledger, redact, site

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
EM_DASH = "\u2014"


def test_public_names_have_numpy_sections() -> None:
    for name in open_ledger.__all__:
        obj = getattr(open_ledger, name)
        doc = inspect.getdoc(obj)
        assert doc and len(doc) > 40, name
        if inspect.isfunction(obj):
            params = [p for p in inspect.signature(obj).parameters]
            if params:
                assert "Parameters" in doc, name
            assert "Returns" in doc, name


def test_every_module_function_class_has_docstring() -> None:
    for mod in (ledger, redact, site, cli):
        assert inspect.getdoc(mod), mod.__name__
        for name, obj in vars(mod).items():
            if getattr(obj, "__module__", None) != mod.__name__:
                continue
            if inspect.isfunction(obj) or inspect.isclass(obj):
                assert inspect.getdoc(obj), f"{mod.__name__}.{name}"


def test_no_em_dashes_in_prose_and_source() -> None:
    files = [ROOT / "README.md", ROOT / "CHANGELOG.md", *DOCS.rglob("*.md")]
    files += list((ROOT / "src").rglob("*.py")) + list((ROOT / "scripts").rglob("*.py"))
    files += list((ROOT / "examples").glob("*.py")) + list(DOCS.glob("book/*.ipynb"))
    bad = [str(f) for f in files if EM_DASH in f.read_text(encoding="utf-8")]
    assert bad == []


def _nav_files(text: str) -> set[str]:
    nav = text[text.index("nav:") :]
    return set(re.findall(r"[\w./-]+\.(?:md|ipynb)", nav))


def test_nav_entries_exist_and_every_page_is_in_nav() -> None:
    nav = _nav_files((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    assert len(nav) >= 35
    for rel in nav:
        assert (DOCS / rel).exists(), rel
    pages = {p.relative_to(DOCS).as_posix() for p in [*DOCS.rglob("*.md"), *DOCS.rglob("*.ipynb")]}
    assert pages - nav == set()


def test_internal_markdown_links_resolve() -> None:
    link = re.compile(r"\]\(([^)#\s]+?)(?:#[^)]*)?\)")
    for page in DOCS.rglob("*.md"):
        for target in link.findall(page.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            assert (page.parent / target).resolve().exists(), f"{page}: {target}"


def test_images_referenced_exist() -> None:
    img = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
    for page in DOCS.rglob("*.md"):
        for target in img.findall(page.read_text(encoding="utf-8")):
            assert (page.parent / target).resolve().exists(), f"{page}: {target}"


def test_notebooks_are_executed_and_error_free() -> None:
    books = sorted(DOCS.glob("book/*.ipynb"))
    assert len(books) >= 6
    for nb in books:
        data = json.loads(nb.read_text(encoding="utf-8"))
        code = [c for c in data["cells"] if c["cell_type"] == "code"]
        assert code, nb
        for c in code:
            assert c["execution_count"] is not None, nb
            for out in c["outputs"]:
                assert out.get("output_type") != "error", nb


def test_measurement_data_files_present_and_consistent() -> None:
    camp = json.loads((DOCS / "data" / "tamper_campaign.json").read_text(encoding="utf-8"))
    assert all(c["detected"] for c in camp["cells"])
    assert len(camp["cells"]) == 72
    for name in ("scaling", "coarsening", "avalanche"):
        assert (DOCS / "data" / f"{name}.json").exists()


def test_every_figure_script_output_is_committed() -> None:
    for name in ("scaling", "tamper_campaign", "avalanche", "coarsening_latitude"):
        assert (DOCS / "img" / f"{name}.png").exists()
