"""Hard rule 7: forbid safety-verdict language in package code and templates."""

from __future__ import annotations

import re
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src" / "open_ledger"
FORBIDDEN = [
    re.compile(r"\bsafe\b", re.IGNORECASE),
    re.compile(r"unsafe\s+to\s+occupy", re.IGNORECASE),
    re.compile(r"\bcleared\b", re.IGNORECASE),
    re.compile(r"\bcondemned\b", re.IGNORECASE),
]


def test_no_forbidden_verdict_phrases() -> None:
    for path in SRC_DIR.rglob("*"):
        if path.is_file() and path.suffix in {".py", ".html", ".txt", ".md"}:
            text = path.read_text(encoding="utf-8")
            for pattern in FORBIDDEN:
                match = pattern.search(text)
                assert match is None, f"Forbidden phrase {match.group(0)!r} in {path}"
