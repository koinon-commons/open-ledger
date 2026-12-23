"""Tests for ledger publish, redaction, and verification."""

from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger.ledger import publish_assessments, verify_ledger
from open_ledger.redact import redact_assessment


def _sample_assessment(bid: str, prov: Provenance = Provenance.MEASURED) -> Assessment:
    return Assessment(
        building_id=bid,
        method_name="test",
        method_version="0.1.0",
        inputs={"obs": prov},
        results={
            "risk": Quantity(value=0.01, unit="1/year", provenance=prov, interval=(0.005, 0.02)),
            "secret_metric": Quantity(
                value=999.0,
                unit="count",
                provenance=prov,
                source_note="SECRET_NOTE_VALUE",
            ),
        },
        seed=1,
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_publish_and_verify(tmp_path: Path) -> None:
    ledger = tmp_path / "ledger"
    a1 = _sample_assessment("B1")
    a2 = _sample_assessment("B2", Provenance.SYNTHETIC)
    publish_assessments(ledger, [a1, a2])

    res = verify_ledger(ledger)
    assert res.ok is True
    assert res.entries_checked == 2


def test_redact_removes_original_value(tmp_path: Path) -> None:
    a = _sample_assessment("B1")
    red, notes = redact_assessment(a, withhold_results=["secret_metric"])
    assert "withheld_result:secret_metric" in notes

    ledger = tmp_path / "ledger"
    publish_assessments(ledger, [red], redactions_by_id={"B1": notes})
    for p in ledger.rglob("*"):
        if p.is_file():
            data = p.read_bytes()
            assert b"SECRET_NOTE_VALUE" not in data
            assert b"999.0" not in data


def _four(tmp_path: Path) -> Path:
    ledger = tmp_path / "ledger"
    publish_assessments(ledger, [_sample_assessment(f"B{i}") for i in range(4)])
    return ledger


def test_verify_names_deleted_first_entry(tmp_path: Path) -> None:
    ledger = _four(tmp_path)
    (ledger / "entries" / "000000.json").unlink()
    res = verify_ledger(ledger)
    assert not res.ok
    assert res.failed_entry == "000000.json"
    assert "count mismatch" in (res.error or "")
    assert "000000.json" in (res.error or "")


def test_verify_names_deleted_middle_entry_not_last_file(tmp_path: Path) -> None:
    ledger = _four(tmp_path)
    (ledger / "entries" / "000001.json").unlink()
    res = verify_ledger(ledger)
    assert not res.ok
    assert res.failed_entry == "000001.json"  # previously reported 000003.json


def test_verify_names_deleted_last_entry(tmp_path: Path) -> None:
    ledger = _four(tmp_path)
    (ledger / "entries" / "000003.json").unlink()
    res = verify_ledger(ledger)
    assert not res.ok
    assert res.failed_entry == "000003.json"


def test_verify_names_first_of_several_deleted_entries(tmp_path: Path) -> None:
    ledger = _four(tmp_path)
    (ledger / "entries" / "000002.json").unlink()
    (ledger / "entries" / "000001.json").unlink()
    res = verify_ledger(ledger)
    assert not res.ok
    assert res.failed_entry == "000001.json"


def test_verify_names_unexpected_extra_file(tmp_path: Path) -> None:
    ledger = _four(tmp_path)
    src = ledger / "entries" / "000003.json"
    (ledger / "entries" / "000004.json").write_bytes(src.read_bytes())
    res = verify_ledger(ledger)
    assert not res.ok
    assert res.failed_entry == "000004.json"
    assert "unexpected" in (res.error or "")


def test_verify_still_fails_when_a_file_is_replaced_by_a_misnamed_one(tmp_path: Path) -> None:
    ledger = _four(tmp_path)
    (ledger / "entries" / "000002.json").rename(ledger / "entries" / "renamed.json")
    res = verify_ledger(ledger)
    assert not res.ok
    assert res.failed_entry == "000002.json"
