"""Generate documentation figures from real runs of open_ledger on SYNTHETIC data.

Run: uv run --group figures python scripts/figures/make_figures.py
Outputs go to docs/img/. Every figure is labelled SYNTHETIC.
"""

from __future__ import annotations

import io
import json
import shutil
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from koinon_schema import Assessment, Provenance, Quantity
from matplotlib.patches import FancyBboxPatch
from PIL import Image

from open_ledger.ledger import publish_assessments, verify_ledger

OUT = Path(__file__).resolve().parents[2] / "docs" / "img"
GREEN, RED, GREY, BLUE = "#2e7d32", "#c62828", "#9e9e9e", "#1565c0"


def synthetic_assessments(n: int) -> list[Assessment]:
    items = []
    for i in range(n):
        items.append(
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
                timestamp=datetime(2026, 1, 1 + i, tzinfo=UTC),
            )
        )
    return items


def load_entries(ledger: Path):
    """Read raw entry JSON (tampered files no longer validate as models)."""
    from types import SimpleNamespace

    files = sorted((ledger / "entries").glob("*.json"))
    return [SimpleNamespace(**json.loads(f.read_text(encoding="utf-8"))) for f in files]


def make_ledger(n: int) -> Path:
    d = Path(tempfile.mkdtemp()) / "ledger"
    publish_assessments(d, synthetic_assessments(n))
    return d


def tamper(ledger: Path, idx: int) -> None:
    p = ledger / "entries" / f"{idx:06d}.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["assessment"]["results"]["r"]["value"] = 9.999
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def draw_chain(ax, entries, states, title):
    ax.set_xlim(0, 4.6 * max(len(entries), 1) + 0.6)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    ax.set_title(title, fontsize=11, loc="left")
    for i, e in enumerate(entries):
        x = 0.4 + i * 4.6
        col = {"ok": GREEN, "bad": RED, "pending": GREY, "unchecked": BLUE}[states[i]]
        ax.add_patch(
            FancyBboxPatch(
                (x, 0.5), 3.6, 2.4, boxstyle="round,pad=0.05", fc="white", ec=col, lw=2.5
            )
        )
        ax.text(x + 0.15, 2.6, f"entry {e.index:06d}", fontsize=9, weight="bold", color=col)
        ax.text(x + 0.15, 2.05, f"prev  {e.prev_hash[:10]}", fontsize=8, family="monospace")
        ax.text(x + 0.15, 1.6, f"asmt  {e.assessment_hash[:10]}", fontsize=8, family="monospace")
        ax.text(x + 0.15, 1.15, f"hash  {e.entry_hash[:10]}", fontsize=8, family="monospace")
        ax.text(
            x + 0.15,
            0.7,
            {"ok": "OK", "bad": "TAMPERED, REJECTED", "pending": "", "unchecked": ""}[states[i]],
            fontsize=8,
            color=col,
            weight="bold",
        )
        if i + 1 < len(entries):
            lc = RED if states[i + 1] == "bad" else GREY
            ax.annotate(
                "",
                xy=(x + 4.6, 1.7),
                xytext=(x + 3.65, 1.7),
                arrowprops={"arrowstyle": "->", "color": lc, "lw": 2},
            )


def fig_chain_svg() -> None:
    ledger = make_ledger(4)
    entries = load_entries(ledger)
    fig, ax = plt.subplots(figsize=(15, 3.2))
    draw_chain(
        ax,
        entries,
        ["ok"] * 4,
        "Hash chain of 4 entries (SYNTHETIC data, real hashes from open_ledger)",
    )
    fig.text(
        0.01,
        0.01,
        "SYNTHETIC. Each entry hash covers the previous entry hash.",
        fontsize=8,
        color="#555",
    )
    fig.savefig(OUT / "chain_structure.svg", bbox_inches="tight")
    fig.savefig(OUT / "chain_structure.png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    shutil.rmtree(ledger.parent, ignore_errors=True)


def fig_tamper() -> None:
    ledger = make_ledger(5)
    entries = load_entries(ledger)
    before = verify_ledger(ledger)
    tamper(ledger, 2)
    after = verify_ledger(ledger)
    fig, axes = plt.subplots(2, 1, figsize=(18, 6.5))
    draw_chain(
        axes[0],
        entries,
        ["ok"] * 5,
        f"Before: verify_ledger ok={before.ok}, {before.entries_checked} entries",
    )
    states = ["ok", "ok", "bad", "pending", "pending"]
    tampered = load_entries(ledger)
    draw_chain(
        axes[1],
        tampered,
        states,
        f"After editing entry 2: ok={after.ok}, failed_entry={after.failed_entry}",
    )
    fig.text(
        0.01,
        0.0,
        f"SYNTHETIC. Verifier message: {(after.error or '').splitlines()[0]}",
        fontsize=9,
        color="#555",
    )
    fig.savefig(OUT / "tamper_detection.png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    shutil.rmtree(ledger.parent, ignore_errors=True)


def fig_timeline() -> None:
    n = 6
    ledger = make_ledger(n)
    rows = []
    for k in (None, 1, 3):
        d = Path(tempfile.mkdtemp()) / "l"
        shutil.copytree(ledger, d)
        if k is not None:
            tamper(d, k)
        res = verify_ledger(d)
        rows.append((k, res))
        shutil.rmtree(d.parent, ignore_errors=True)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for r, (k, res) in enumerate(rows):
        for i in range(n):
            if res.ok or (res.failed_entry and i < int(res.failed_entry[:6])):
                c = GREEN
            elif res.failed_entry and i == int(res.failed_entry[:6]):
                c = RED
            else:
                c = GREY
            ax.scatter(i, -r, s=420, color=c, zorder=3)
        label = "untampered" if k is None else f"entry {k} edited"
        ax.text(n - 0.4, -r, f"{label}: first failure {res.failed_entry}", va="center", fontsize=9)
    ax.set_xlim(-0.6, n + 4.2)
    ax.set_yticks([])
    ax.set_xticks(range(n))
    ax.set_xlabel("entry index (verifier walks left to right, stops at first failure)")
    ax.set_title(
        "Verification timeline (SYNTHETIC): green checked, red first failure, grey not reached"
    )
    fig.savefig(OUT / "verification_timeline.png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    shutil.rmtree(ledger.parent, ignore_errors=True)


def fig_gif() -> None:
    n = 5
    ledger = make_ledger(n)
    entries = load_entries(ledger)
    frames: list[Image.Image] = []

    def snap(k, states, title):
        fig, ax = plt.subplots(figsize=(15, 3.4))
        draw_chain(ax, entries[:k], states, title)
        ax.set_xlim(0, 4.6 * n + 0.6)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=60)
        plt.close(fig)
        buf.seek(0)
        frames.append(Image.open(buf).convert("RGB").copy())

    for k in range(1, n + 1):
        snap(k, ["unchecked"] * k, f"SYNTHETIC: appending entry {k - 1:06d}")
    snap(n, ["ok"] * n, "SYNTHETIC: verify_ledger -> VERIFIED, 5 entries")
    snap(n, ["ok"] * n, "SYNTHETIC: verify_ledger -> VERIFIED, 5 entries")
    tamper(ledger, 2)
    tampered = load_entries(ledger)
    entries[:] = tampered
    snap(
        n,
        ["ok", "ok", "bad", "pending", "pending"],
        "SYNTHETIC: entry 2 edited -> verify FAILED at 000002.json",
    )
    snap(
        n,
        ["ok", "ok", "bad", "pending", "pending"],
        "SYNTHETIC: entry 2 edited -> verify FAILED at 000002.json",
    )
    size = max(f.size for f in frames)
    frames = [f.resize(size) for f in frames]
    durations = [700] * n + [1200, 1200, 1500, 2000]
    frames[0].save(
        OUT / "ledger_demo.gif",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    shutil.rmtree(ledger.parent, ignore_errors=True)


def fig_hero() -> None:
    fig, ax = plt.subplots(figsize=(12.8, 6.4))
    ax.axis("off")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 6.4)
    ax.text(0.6, 5.2, "open-ledger", fontsize=40, weight="bold")
    ax.text(0.6, 4.4, "Append-only, hash-chained ledger of building assessments", fontsize=16)
    ax.text(
        0.6,
        3.9,
        "Offline verification. Explicit redaction. No structural verdicts.",
        fontsize=13,
        color="#555",
    )
    for i in range(4):
        x = 0.6 + i * 3.0
        ax.add_patch(
            FancyBboxPatch(
                (x, 1.2), 2.2, 1.5, boxstyle="round,pad=0.05", fc="white", ec=GREEN, lw=3
            )
        )
        ax.text(x + 0.2, 2.1, f"entry {i}", fontsize=12, weight="bold", color=GREEN)
        ax.text(x + 0.2, 1.6, "sha256(prev + body)", fontsize=8, family="monospace")
        if i < 3:
            ax.annotate(
                "",
                xy=(x + 3.0, 1.95),
                xytext=(x + 2.3, 1.95),
                arrowprops={"arrowstyle": "->", "lw": 2},
            )
    ax.text(0.6, 0.4, "Figures use SYNTHETIC data only.", fontsize=10, color="#555")
    fig.savefig(OUT / "social_preview.png", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig_chain_svg()
    fig_tamper()
    fig_timeline()
    fig_gif()
    fig_hero()
    print("figures written to", OUT)
