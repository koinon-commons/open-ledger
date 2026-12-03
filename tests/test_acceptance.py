"""Acceptance tests L1-L5 for open-ledger."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger.cli import main
from open_ledger.ledger import publish_assessments, verify_ledger
from open_ledger.redact import redact_assessment
from open_ledger.site import build_site

ROOT = Path(__file__).resolve().parent.parent


def _mk_assessment(bid: str, prov: Provenance = Provenance.MEASURED) -> Assessment:
    return Assessment(
        building_id=bid,
        method_name="test",
        method_version="0.1.0",
        inputs={"obs": prov},
        results={
            "risk": Quantity(value=0.02, unit="1/year", provenance=prov, interval=(0.01, 0.03)),
            "sensitive_field": Quantity(
                value=12345.0,
                unit="count",
                provenance=prov,
                source_note="SENSITIVE_TOKEN_XYZ",
            ),
        },
        seed=1,
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_L1_verify_passes_and_detects_single_byte_tampering(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger"
    publish_assessments(ledger, [_mk_assessment("B1"), _mk_assessment("B2")])
    assert verify_ledger(ledger).ok is True

    target = ledger / "entries" / "000001.json"
    raw = bytearray(target.read_bytes())
    idx = raw.index(b"B2")
    raw[idx + 1] = ord("9")
    target.write_bytes(bytes(raw))

    res = verify_ledger(ledger)
    assert res.ok is False
    assert res.failed_entry == "000001.json"


def test_L2_removing_or_reordering_entries_fails_verify(tmp_path: Path) -> None:
    ledger_rem = tmp_path / "ledger_rem"
    publish_assessments(ledger_rem, [_mk_assessment("B1"), _mk_assessment("B2")])
    (ledger_rem / "entries" / "000000.json").unlink()
    assert verify_ledger(ledger_rem).ok is False

    ledger_reord = tmp_path / "ledger_reord"
    publish_assessments(ledger_reord, [_mk_assessment("B1"), _mk_assessment("B2")])
    p0 = ledger_reord / "entries" / "000000.json"
    p1 = ledger_reord / "entries" / "000001.json"
    t0 = p0.read_text(encoding="utf-8")
    t1 = p1.read_text(encoding="utf-8")
    p0.write_text(t1, encoding="utf-8")
    p1.write_text(t0, encoding="utf-8")
    assert verify_ledger(ledger_reord).ok is False


def test_L3_redacted_record_never_contains_original_value(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger_red"
    orig = _mk_assessment("B1")
    red, notes = redact_assessment(orig, withhold_results=["sensitive_field"])
    publish_assessments(ledger, [red], redactions_by_id={"B1": notes})

    for fpath in ledger.rglob("*"):
        if fpath.is_file():
            content = fpath.read_bytes()
            assert b"SENSITIVE_TOKEN_XYZ" not in content
            assert b"12345.0" not in content


def test_L4_publish_with_no_records_named_exits_nonzero(tmp_path: Path) -> None:
    src = ROOT / "examples" / "assessments.json"
    ledger = tmp_path / "ledger_empty"
    rc = main(["publish", str(src), "--ledger", str(ledger)])
    assert rc != 0


def test_L5_static_site_builds_offline_with_provenance_banner(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger_site"
    publish_assessments(ledger, [_mk_assessment("B1", Provenance.SYNTHETIC)])
    site_dir = tmp_path / "site"
    index_path = build_site(ledger, site_dir)

    index_html = index_path.read_text(encoding="utf-8")
    entry_html = (site_dir / "entries" / "000000.html").read_text(encoding="utf-8")
    assert "PROVENANCE NOTICE (SYNTHETIC)" in index_html
    assert "PROVENANCE NOTICE (SYNTHETIC)" in entry_html
    assert not re.search(r"https?://", index_html, re.IGNORECASE)
