"""Append-only, hash-chained file ledger for Koinon Assessments."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from koinon_schema import Assessment
from pydantic import BaseModel, Field


def _canonical(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


class LedgerEntry(BaseModel):
    """Single immutable entry in the append-only ledger."""

    index: int = Field(ge=0)
    timestamp: datetime
    prev_hash: str
    assessment_hash: str
    assessment: Assessment
    redactions: list[str] = Field(default_factory=list)
    signature_status: str = "unsigned"
    entry_hash: str = ""

    def compute_entry_hash(self) -> str:
        data = self.model_dump(mode="json", exclude={"entry_hash"})
        return hashlib.sha256(_canonical(data).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class VerifyResult:
    """Verification outcome for an open-ledger directory."""

    ok: bool
    entries_checked: int
    error: str | None = None
    failed_entry: str | None = None


def _entry_filename(index: int) -> str:
    return f"{index:06d}.json"


def _read_head(ledger_dir: Path) -> tuple[int, str]:
    head_path = ledger_dir / "head.json"
    if not head_path.exists():
        return 0, "GENESIS"
    raw = json.loads(head_path.read_text(encoding="utf-8"))
    return int(raw["count"]), str(raw["head_hash"])


def publish_assessments(
    ledger_dir: Path,
    assessments: list[Assessment],
    redactions_by_id: dict[str, list[str]] | None = None,
    signing_key_id: str | None = None,
) -> list[LedgerEntry]:
    """Append selected assessments to the ledger. Refuses empty selection."""
    if not assessments:
        raise ValueError("publish requires at least one named assessment record.")

    entries_dir = ledger_dir / "entries"
    entries_dir.mkdir(parents=True, exist_ok=True)
    count, prev_hash = _read_head(ledger_dir)

    sig_status = f"signed-stub:{signing_key_id}" if signing_key_id else "unsigned"
    created: list[LedgerEntry] = []

    for offset, assessment in enumerate(assessments):
        idx = count + offset
        reds = (redactions_by_id or {}).get(assessment.building_id, [])
        entry = LedgerEntry(
            index=idx,
            timestamp=datetime.now(UTC),
            prev_hash=prev_hash,
            assessment_hash=assessment.content_hash,
            assessment=assessment,
            redactions=reds,
            signature_status=sig_status,
        )
        entry = entry.model_copy(update={"entry_hash": entry.compute_entry_hash()})
        fpath = entries_dir / _entry_filename(idx)
        fpath.write_text(entry.model_dump_json(indent=2) + "\n", encoding="utf-8")
        prev_hash = entry.entry_hash
        created.append(entry)

    head_data = {"count": count + len(created), "head_hash": prev_hash}
    (ledger_dir / "head.json").write_text(json.dumps(head_data, indent=2) + "\n", encoding="utf-8")
    return created


def load_entries(ledger_dir: Path) -> list[LedgerEntry]:
    """Load all ledger entries in index order."""
    entries_dir = ledger_dir / "entries"
    if not entries_dir.exists():
        return []
    files = sorted(entries_dir.glob("*.json"))
    return [LedgerEntry.model_validate_json(p.read_text(encoding="utf-8")) for p in files]


def verify_ledger(ledger_dir: Path) -> VerifyResult:
    """Verify hash chain, indices, and head pointer; report first broken link."""
    head_path = ledger_dir / "head.json"
    entries_dir = ledger_dir / "entries"
    if not head_path.exists() or not entries_dir.exists():
        return VerifyResult(
            ok=False, entries_checked=0, error="Ledger is missing head.json or entries/."
        )

    try:
        head = json.loads(head_path.read_text(encoding="utf-8"))
        expected_count = int(head["count"])
        expected_head_hash = str(head["head_hash"])
    except Exception as exc:
        return VerifyResult(ok=False, entries_checked=0, error=f"Invalid head.json: {exc}")

    actual_files = sorted(entries_dir.glob("*.json"))
    if len(actual_files) != expected_count:
        return VerifyResult(
            ok=False,
            entries_checked=0,
            error=(
                f"Entry count mismatch: head expects {expected_count}, "
                f"found {len(actual_files)}."
            ),
            failed_entry=_entry_filename(min(len(actual_files), max(0, expected_count - 1))),
        )

    expected_prev = "GENESIS"
    for idx in range(expected_count):
        fname = _entry_filename(idx)
        fpath = entries_dir / fname
        if not fpath.exists():
            return VerifyResult(
                ok=False,
                entries_checked=idx,
                error=f"Missing ledger entry {fname}.",
                failed_entry=fname,
            )
        try:
            entry = LedgerEntry.model_validate_json(fpath.read_text(encoding="utf-8"))
        except Exception as exc:
            return VerifyResult(
                ok=False,
                entries_checked=idx,
                error=f"Corrupted entry {fname}: {exc}",
                failed_entry=fname,
            )

        if entry.index != idx:
            return VerifyResult(
                ok=False,
                entries_checked=idx,
                error=f"Index mismatch in {fname}: expected {idx}, got {entry.index}.",
                failed_entry=fname,
            )
        if entry.prev_hash != expected_prev:
            return VerifyResult(
                ok=False,
                entries_checked=idx,
                error=f"Broken prev_hash link in {fname}.",
                failed_entry=fname,
            )
        if entry.assessment_hash != entry.assessment.content_hash:
            return VerifyResult(
                ok=False,
                entries_checked=idx,
                error=f"Assessment content_hash mismatch in {fname}.",
                failed_entry=fname,
            )
        if entry.entry_hash != entry.compute_entry_hash():
            return VerifyResult(
                ok=False,
                entries_checked=idx,
                error=f"Entry hash mismatch in {fname}.",
                failed_entry=fname,
            )
        expected_prev = entry.entry_hash

    if expected_prev != expected_head_hash:
        return VerifyResult(
            ok=False,
            entries_checked=expected_count,
            error="Head hash mismatch.",
            failed_entry=_entry_filename(max(0, expected_count - 1)),
        )

    return VerifyResult(ok=True, entries_checked=expected_count)
