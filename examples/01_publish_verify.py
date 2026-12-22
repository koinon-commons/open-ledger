"""Publish two ILLUSTRATIVE records, verify the chain and render the site.

Run: uv run python examples/01_publish_verify.py
"""

import json
import tempfile
from pathlib import Path

from koinon_schema import Assessment

from open_ledger import build_site, publish_assessments, verify_ledger

HERE = Path(__file__).resolve().parent


def main() -> int:
    items = json.loads((HERE / "assessments.json").read_text(encoding="utf-8"))
    assessments = [Assessment.model_validate(i) for i in items]
    root = Path(tempfile.mkdtemp())
    publish_assessments(root / "ledger", assessments)
    result = verify_ledger(root / "ledger")
    print(f"verified={result.ok} entries={result.entries_checked}")
    index = build_site(root / "ledger", root / "site")
    print(f"site index written: {index.name}")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
