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
    """Serialise ``payload`` to canonical JSON (sorted keys, compact, ASCII-escaped)."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


class LedgerEntry(BaseModel):
    """Single immutable entry in the append-only ledger.

    An entry binds one ``koinon_schema.Assessment`` to its position in the chain. The
    ``entry_hash`` is the SHA-256 of the canonical JSON of every other field, so it covers
    ``prev_hash`` and therefore the whole history before it.

    Attributes
    ----------
    index : int
        Zero-based position in the chain; also the file stem (``entries/000000.json``).
    timestamp : datetime
        Time the entry was appended (UTC). This is when it was published, not when the
        assessment was computed.
    prev_hash : str
        ``entry_hash`` of the previous entry, or the literal ``"GENESIS"`` for index 0.
    assessment_hash : str
        The assessment's own ``content_hash``, stored so the entry can be checked against it.
    assessment : Assessment
        The (possibly redacted) assessment being published.
    redactions : list of str
        Labels of redactions applied before publication. Labels never contain original values.
    signature_status : str
        ``"unsigned"`` or ``"signed-stub:<key id>"``. Signing is a stub: no signature is made.
    entry_hash : str
        Hex SHA-256 of the canonical JSON of all other fields. Empty until computed.
    """

    index: int = Field(ge=0)
    timestamp: datetime
    prev_hash: str
    assessment_hash: str
    assessment: Assessment
    redactions: list[str] = Field(default_factory=list)
    signature_status: str = "unsigned"
    entry_hash: str = ""

    def compute_entry_hash(self) -> str:
        """Return the hex SHA-256 of the canonical JSON of every field except ``entry_hash``.

        Returns
        -------
        str
            64-character lowercase hex digest. Canonical JSON uses sorted keys, compact
            separators and ASCII escaping, so equal content always yields the same digest.
        """
        data = self.model_dump(mode="json", exclude={"entry_hash"})
        return hashlib.sha256(_canonical(data).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class VerifyResult:
    """Verification outcome for an open-ledger directory.

    Attributes
    ----------
    ok : bool
        True only if every check passed.
    entries_checked : int
        Number of entries verified before the first failure (all of them when ``ok``).
    error : str or None
        Human-readable reason for the first failure; ``None`` when ``ok``.
    failed_entry : str or None
        File name of the first failing entry (for example ``"000002.json"``), if one applies.
    """

    ok: bool
    entries_checked: int
    error: str | None = None
    failed_entry: str | None = None


def _entry_filename(index: int) -> str:
    """Return the zero-padded file name for entry ``index``."""
    return f"{index:06d}.json"


def _read_head(ledger_dir: Path) -> tuple[int, str]:
    """Return ``(count, head_hash)`` from ``head.json``, or ``(0, "GENESIS")`` if absent."""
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
    """Append selected assessments to the ledger. Refuses empty selection.

    Parameters
    ----------
    ledger_dir : Path
        Ledger directory. ``entries/`` and ``head.json`` are created if missing.
    assessments : list of Assessment
        Records to publish, in order. Must be non-empty and already redacted if needed.
    redactions_by_id : dict of str to list of str, optional
        Redaction labels per ``building_id``, stored on the entry. Labels only, never values.
    signing_key_id : str, optional
        Recorded as ``signed-stub:<id>``. No signature is produced.

    Returns
    -------
    list of LedgerEntry
        The entries created, in index order.

    Raises
    ------
    ValueError
        If ``assessments`` is empty.
    """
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
    """Load all ledger entries in index order.

    Parameters
    ----------
    ledger_dir : Path
        Ledger directory.

    Returns
    -------
    list of LedgerEntry
        Parsed entries sorted by file name; empty if ``entries/`` does not exist. Hashes are
        not checked here; use :func:`verify_ledger`. A malformed file raises a pydantic error.
    """
    entries_dir = ledger_dir / "entries"
    if not entries_dir.exists():
        return []
    files = sorted(entries_dir.glob("*.json"))
    return [LedgerEntry.model_validate_json(p.read_text(encoding="utf-8")) for p in files]


def verify_ledger(ledger_dir: Path) -> VerifyResult:
    """Verify hash chain, indices, and head pointer; report first broken link.

    Parameters
    ----------
    ledger_dir : Path
        Ledger directory containing ``head.json`` and ``entries/``.

    Returns
    -------
    VerifyResult
        ``ok=True`` if the head count matches the file count and, for every entry in order,
        the index, ``prev_hash`` link, ``assessment_hash`` and ``entry_hash`` all check out and
        the last hash equals ``head_hash``. Otherwise ``ok=False`` with the first failure.
    """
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
        present = {f.name for f in actual_files}
        expected_names = [_entry_filename(i) for i in range(expected_count)]
        missing = [n for n in expected_names if n not in present]
        extra = sorted(present - set(expected_names))
        culprit = missing[0] if missing else (extra[0] if extra else None)
        where = ""
        if missing:
            where = f" First missing entry: {missing[0]}."
        elif extra:
            where = f" First unexpected file: {extra[0]}."
        return VerifyResult(
            ok=False,
            entries_checked=0,
            error=(
                f"Entry count mismatch: head expects {expected_count}, "
                f"found {len(actual_files)}.{where}"
            ),
            failed_entry=culprit,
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
