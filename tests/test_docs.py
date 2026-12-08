"""Documentation criteria D1-D4."""

from __future__ import annotations

import re
import subprocess
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PREFIXES = ("feat:", "fix:", "test:", "docs:", "refactor:", "chore:", "wip:")


def test_D1_every_module_has_docs_page() -> None:
    for mod in (ROOT / "src" / "open_ledger").glob("*.py"):
        if mod.stem == "__init__":
            continue
        assert (ROOT / "docs" / f"{mod.stem}.md").exists(), mod.stem
    for name in ("index", "METHODS", "DECISIONS", "DEPENDENCIES", "NEEDS_SOURCES"):
        assert (ROOT / "docs" / f"{name}.md").exists(), name


def test_D2_example_blocks_run() -> None:
    n = 0
    for page in (ROOT / "docs").glob("*.md"):
        text = page.read_text(encoding="utf-8")
        for block in re.findall(r"```python example\n(.*?)```", text, re.S):
            exec(compile(block, str(page), "exec"), {})
            n += 1
    assert n >= 2


def test_D3_changelog_matches_tags_and_version() -> None:
    tags = subprocess.run(
        ["git", "tag", "--list", "v*"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    log = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    for tag in tags:
        assert f"## {tag}" in log, tag
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    if tags:
        latest = max(
            tags, key=lambda t: ([int(x) for x in re.findall(r"\d+", t)[:3]], "-" not in t)
        )
        assert latest.lstrip("v").split("-")[0] == version.split("-")[0]


LEGACY = {
    "Scaffold open-ledger repository",
    "Add gates.json and gate runner",
    "Add append-only hash-chained ledger and redaction",
    "Add static site, CLI, examples, and L1-L5 acceptance tests",
}


def test_D4_commit_subjects_and_no_trailers() -> None:
    out = subprocess.run(
        ["git", "log", "--format=%s%x1f%b%x1e"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    for rec in filter(None, out.split("")):
        subject, _, body = rec.strip().partition("")
        if not subject:
            continue
        assert "Co-Authored-By" not in body and "Signed-off-by" not in body, subject
        # The four commits made before the prefix rule was applied are recorded as legacy.
        assert subject.startswith(PREFIXES) or subject in LEGACY, subject
