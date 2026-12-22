"""CLI exit codes and behaviour."""

import json
from pathlib import Path

from open_ledger.cli import main

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "examples" / "assessments.json"


def test_publish_verify_site_roundtrip(tmp_path: Path, capsys) -> None:
    ledger = tmp_path / "l"
    assert main(["publish", str(SRC), "--ids", "SCH-001", "SCH-002", "--ledger", str(ledger)]) == 0
    assert "Published 2 entries" in capsys.readouterr().out
    assert main(["verify", str(ledger)]) == 0
    assert "VERIFIED: 2 entries." in capsys.readouterr().out
    assert main(["site", str(ledger), "--out", str(tmp_path / "s")]) == 0
    assert (tmp_path / "s" / "index.html").exists()
    assert (tmp_path / "s" / "entries" / "000001.html").exists()


def test_publish_without_ids_exits_2(tmp_path: Path) -> None:
    assert main(["publish", str(SRC), "--ledger", str(tmp_path / "l")]) == 2


def test_publish_unmatched_ids_exits_2(tmp_path: Path) -> None:
    assert main(["publish", str(SRC), "--ids", "NOPE", "--ledger", str(tmp_path / "l")]) == 2
    assert not (tmp_path / "l").exists()


def test_publish_appends_on_second_call(tmp_path: Path) -> None:
    ledger = tmp_path / "l"
    assert main(["publish", str(SRC), "--ids", "SCH-001", "--ledger", str(ledger)]) == 0
    assert main(["publish", str(SRC), "--ids", "SCH-002", "--ledger", str(ledger)]) == 0
    head = json.loads((ledger / "head.json").read_text(encoding="utf-8"))
    assert head["count"] == 2
    assert main(["verify", str(ledger)]) == 0


def test_verify_failure_exits_1_and_names_entry(tmp_path: Path, capsys) -> None:
    ledger = tmp_path / "l"
    main(["publish", str(SRC), "--ids", "SCH-001", "SCH-002", "--ledger", str(ledger)])
    capsys.readouterr()
    p = ledger / "entries" / "000001.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["redactions"] = ["forged"]
    p.write_text(json.dumps(data), encoding="utf-8")
    assert main(["verify", str(ledger)]) == 1
    assert "000001.json" in capsys.readouterr().err


def test_signing_key_id_is_stub_label(tmp_path: Path) -> None:
    ledger = tmp_path / "l"
    main(
        ["publish", str(SRC), "--ids", "SCH-001", "--ledger", str(ledger), "--signing-key-id", "k1"]
    )
    e = json.loads((ledger / "entries" / "000000.json").read_text(encoding="utf-8"))
    assert e["signature_status"] == "signed-stub:k1"


def test_withhold_results_flag(tmp_path: Path) -> None:
    ledger = tmp_path / "l"
    main(
        [
            "publish",
            str(SRC),
            "--ids",
            "SCH-002",
            "--ledger",
            str(ledger),
            "--withhold-results",
            "nonexistent",
        ]
    )
    e = json.loads((ledger / "entries" / "000000.json").read_text(encoding="utf-8"))
    assert e["redactions"] == []
