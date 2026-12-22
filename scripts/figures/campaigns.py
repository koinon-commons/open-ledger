"""Real-run experiments on open_ledger used by figures, notebooks and tests.

Everything here builds small SYNTHETIC ledgers in temporary directories, applies a documented
mutation, and records what ``verify_ledger`` returns. Nothing is simulated: the verifier under
test is the shipped one.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger.ledger import LedgerEntry, publish_assessments, verify_ledger


def synthetic_assessments(n: int) -> list[Assessment]:
    """Return ``n`` SYNTHETIC assessments with fixed timestamps, seeds and values."""
    out = []
    for i in range(n):
        out.append(
            Assessment(
                building_id=f"SYN-{i + 1:03d}",
                method_name="demo-screen",
                method_version="0.1.0",
                inputs={"inventory": Provenance.SYNTHETIC},
                results={
                    "r": Quantity(
                        value=round(0.01 * (i + 1), 3),
                        unit="1/year",
                        provenance=Provenance.SYNTHETIC,
                    )
                },
                seed=i,
                timestamp=datetime(2026, 1, 1 + i % 28, tzinfo=UTC),
            )
        )
    return out


def make_ledger(n: int, root: Path | None = None) -> Path:
    """Publish ``n`` SYNTHETIC assessments into a fresh ledger and return its directory."""
    base = Path(tempfile.mkdtemp()) if root is None else root
    d = base / "ledger"
    publish_assessments(d, synthetic_assessments(n))
    return d


def _path(d: Path, k: int) -> Path:
    return d / "entries" / f"{k:06d}.json"


def _edit(d: Path, k: int, fn: Callable[[dict], None]) -> None:
    p = _path(d, k)
    data = json.loads(p.read_text(encoding="utf-8"))
    fn(data)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _flip_digit(d: Path, k: int) -> None:
    p = _path(d, k)
    raw = bytearray(p.read_bytes())
    i = raw.index(b'"value"') + len(b'"value": ')
    raw[i] = ord("7") if raw[i] != ord("7") else ord("3")
    p.write_bytes(bytes(raw))


def _swap(d: Path, k: int) -> None:
    a, b = _path(d, k), _path(d, k + 1)
    tmp = a.with_suffix(".tmp")
    a.rename(tmp)
    b.rename(a)
    tmp.rename(b)


def _delete(d: Path, k: int) -> None:
    _path(d, k).unlink()


def _append_forged(d: Path, k: int) -> None:
    n = len(list((d / "entries").glob("*.json")))
    shutil.copy(_path(d, n - 1), _path(d, n))


FAKE = "0" * 64

MUTATIONS: dict[str, Callable[[Path, int], None]] = {
    "change result value": lambda d, k: _edit(
        d, k, lambda e: e["assessment"]["results"]["r"].__setitem__("value", 0.999)
    ),
    "change building_id": lambda d, k: _edit(
        d, k, lambda e: e["assessment"].__setitem__("building_id", "FORGED")
    ),
    "change entry timestamp": lambda d, k: _edit(
        d, k, lambda e: e.__setitem__("timestamp", "2030-01-01T00:00:00Z")
    ),
    "add redaction label": lambda d, k: _edit(d, k, lambda e: e["redactions"].append("x")),
    "change signature_status": lambda d, k: _edit(
        d, k, lambda e: e.__setitem__("signature_status", "signed-stub:attacker")
    ),
    "overwrite prev_hash": lambda d, k: _edit(d, k, lambda e: e.__setitem__("prev_hash", FAKE)),
    "overwrite assessment_hash": lambda d, k: _edit(
        d, k, lambda e: e.__setitem__("assessment_hash", FAKE)
    ),
    "overwrite entry_hash": lambda d, k: _edit(d, k, lambda e: e.__setitem__("entry_hash", FAKE)),
    "change index field": lambda d, k: _edit(d, k, lambda e: e.__setitem__("index", k + 5)),
    "flip one digit in raw bytes": _flip_digit,
    "delete entry file": _delete,
    "swap with next entry": _swap,
    "append forged entry": _append_forged,
}

NOT_APPLICABLE = {"swap with next entry": "last", "append forged entry": "not_last"}


def tamper_campaign(n: int = 6) -> dict:
    """Apply every mutation to every applicable entry of an ``n``-entry ledger and verify.

    Returns
    -------
    dict
        ``{"n": n, "cells": [{"mutation", "entry", "detected", "failed_entry", "error"}]}``
        where ``detected`` is ``not verify_ledger(...).ok``.
    """
    cells = []
    for name, fn in MUTATIONS.items():
        for k in range(n):
            rule = NOT_APPLICABLE.get(name)
            if (rule == "last" and k == n - 1) or (rule == "not_last" and k != n - 1):
                continue
            base = Path(tempfile.mkdtemp())
            try:
                d = make_ledger(n, base)
                fn(d, k)
                res = verify_ledger(d)
                cells.append(
                    {
                        "mutation": name,
                        "entry": k,
                        "detected": not res.ok,
                        "failed_entry": res.failed_entry,
                        "error": res.error,
                    }
                )
            finally:
                shutil.rmtree(base, ignore_errors=True)
    return {"n": n, "cells": cells}


def _rehash_chain(d: Path, upto: int, mutate: Callable[[dict], None] | None = None) -> None:
    """Recompute every hash for entries ``0..upto-1`` and rewrite ``head.json`` consistently."""
    prev = "GENESIS"
    for k in range(upto):
        p = _path(d, k)
        data = json.loads(p.read_text(encoding="utf-8"))
        if k == 0 and mutate is not None:
            mutate(data)
        data["prev_hash"] = prev
        # Rebuild the nested assessment so its own content_hash is recomputed too.
        data["assessment"].pop("content_hash", None)
        data["assessment"].pop("overall_provenance", None)
        asm = Assessment.model_validate(data["assessment"])
        data["assessment"] = asm.model_dump(mode="json")
        data["assessment_hash"] = asm.content_hash
        data["entry_hash"] = ""
        entry = LedgerEntry.model_validate(data)
        entry = entry.model_copy(update={"entry_hash": entry.compute_entry_hash()})
        p.write_text(entry.model_dump_json(indent=2) + "\n", encoding="utf-8")
        prev = entry.entry_hash
    (d / "head.json").write_text(
        json.dumps({"count": upto, "head_hash": prev}, indent=2) + "\n", encoding="utf-8"
    )


def known_limit_experiments(n: int = 6) -> list[dict]:
    """Run attacks that verification is NOT designed to stop, and report what it says.

    Returns
    -------
    list of dict
        One record per experiment with ``name``, ``verify_ok`` and a ``note``.
    """
    out = []
    # 1. Tail rollback with a consistent head.json.
    base = Path(tempfile.mkdtemp())
    try:
        d = make_ledger(n, base)
        head = json.loads((d / "head.json").read_text(encoding="utf-8"))
        prev_entry = json.loads(_path(d, n - 2).read_text(encoding="utf-8"))
        _path(d, n - 1).unlink()
        (d / "head.json").write_text(
            json.dumps({"count": n - 1, "head_hash": prev_entry["entry_hash"]}), encoding="utf-8"
        )
        res = verify_ledger(d)
        out.append(
            {
                "name": "drop last entry and rewrite head.json",
                "verify_ok": res.ok,
                "note": "Looks like a ledger that never had the last entry. "
                f"Original head was {head['head_hash'][:12]}; only an external copy reveals it.",
            }
        )
    finally:
        shutil.rmtree(base, ignore_errors=True)
    # 2. Whole-chain rebuild after editing entry 0.
    base = Path(tempfile.mkdtemp())
    try:
        d = make_ledger(n, base)
        _rehash_chain(
            d,
            n,
            mutate=lambda e: e["assessment"]["results"]["r"].__setitem__("value", 0.999),
        )
        res = verify_ledger(d)
        out.append(
            {
                "name": "edit entry 0 and recompute every hash and head.json",
                "verify_ok": res.ok,
                "note": "A consistent rewrite verifies. The new head hash differs from the "
                "published one, which is the only thing that exposes it.",
            }
        )
    finally:
        shutil.rmtree(base, ignore_errors=True)
    return out


def avalanche(trials: int = 2000, seed: int = 0) -> list[int]:
    """Hamming distance (bits) between SHA-256 digests of an entry body and a one-bit variant.

    Uses a real ledger entry's canonical JSON, flips one pseudo-random bit of the encoded
    bytes per trial (seeded) and counts differing digest bits.
    """
    import random

    rng = random.Random(seed)
    d = make_ledger(1)
    entry = LedgerEntry.model_validate_json(_path(d, 0).read_text(encoding="utf-8"))
    data = entry.model_dump(mode="json", exclude={"entry_hash"})
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    h0 = int.from_bytes(hashlib.sha256(raw).digest(), "big")
    dists = []
    for _ in range(trials):
        b = bytearray(raw)
        pos = rng.randrange(len(b) * 8)
        b[pos // 8] ^= 1 << (pos % 8)
        h1 = int.from_bytes(hashlib.sha256(bytes(b)).digest(), "big")
        dists.append((h0 ^ h1).bit_count())
    shutil.rmtree(d.parent, ignore_errors=True)
    return dists
