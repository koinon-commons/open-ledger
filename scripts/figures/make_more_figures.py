"""Generate the measurement figures and data files for the docs from real runs.

Run: uv run --group figures python scripts/figures/make_more_figures.py
Outputs: docs/img/*.png and docs/data/*.json. All ledgers are SYNTHETIC. Timings are from the
machine that ran the script and are recorded in docs/data/scaling.json.
"""

from __future__ import annotations

import json
import math
import platform
import random
import shutil
import statistics
import sys
import tempfile
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from koinon_schema import Location

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaigns  # noqa: E402

from open_ledger.ledger import publish_assessments, verify_ledger  # noqa: E402
from open_ledger.redact import coarsen_location  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / "docs" / "img"
DATA = ROOT / "docs" / "data"
GREEN, RED, GREY, BLUE, AMBER = "#2e7d32", "#c62828", "#bdbdbd", "#1565c0", "#d97706"


def _stamp(fig, text: str) -> None:
    fig.text(0.01, 0.005, text, fontsize=7, color="#555")


def fig_scaling() -> None:
    sizes = [10, 50, 100, 250, 500, 1000]
    rows = []
    for n in sizes:
        tmp = Path(tempfile.mkdtemp())
        d = tmp / "ledger"
        items = campaigns.synthetic_assessments(n)
        t0 = time.perf_counter()
        publish_assessments(d, items)
        pub = time.perf_counter() - t0
        # The first verification reads files that were just written. On the machine used it
        # is dominated by file-open latency (antivirus scanning of new files), so it is
        # recorded separately. Warm verification is the median of the next 5 passes.
        timings = []
        for _ in range(6):
            t0 = time.perf_counter()
            res = verify_ledger(d)
            timings.append(time.perf_counter() - t0)
            assert res.ok
        size_b = sum(p.stat().st_size for p in (d / "entries").glob("*.json"))
        shutil.rmtree(tmp, ignore_errors=True)
        rows.append(
            {
                "n": n,
                "publish_s": pub,
                "verify_first_s": timings[0],
                "verify_s": statistics.median(timings[1:]),
                "bytes": size_b,
            }
        )
    meta = {
        "machine": platform.platform(),
        "python": platform.python_version(),
        "statistic": "verify_s is the median of 5 warm passes after one first pass",
        "note": "Wall-clock timings on the machine above; they vary by machine and disk. "
        "verify_first_s can be much larger than verify_s because of file-system caching "
        "and scanning of newly written files.",
    }
    (DATA / "scaling.json").write_text(
        json.dumps({"meta": meta, "rows": rows}, indent=2) + chr(10), encoding="utf-8"
    )
    n = np.array([r["n"] for r in rows])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    ax[0].loglog(n, [r["verify_s"] for r in rows], "o-", color=BLUE, label="verify (warm)")
    ax[0].loglog(
        n, [r["verify_first_s"] for r in rows], "^-", color=RED, label="verify (first pass)"
    )
    ax[0].loglog(n, [r["publish_s"] for r in rows], "s-", color=AMBER, label="publish")
    ref = rows[-1]["verify_s"] * n / n[-1]
    ax[0].loglog(n, ref, "--", color="#777", label="linear reference")
    ax[0].set_xlabel("entries n")
    ax[0].set_ylabel("seconds")
    ax[0].set_title("Time vs ledger length", loc="left", fontsize=10)
    ax[0].legend(fontsize=8)
    ax[1].plot(n, [r["bytes"] / 1024 for r in rows], "o-", color=GREEN)
    ax[1].set_xlabel("entries n")
    ax[1].set_ylabel("entries/ size on disk (KiB)")
    ax[1].set_title("Disk footprint", loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    _stamp(fig, f"SYNTHETIC ledgers. {meta['machine']}, Python {meta['python']}. Real timings.")
    fig.savefig(IMG / "scaling.png", dpi=130)
    plt.close(fig)


def fig_tamper_matrix() -> None:
    res = campaigns.tamper_campaign(6)
    (DATA / "tamper_campaign.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    names = list(campaigns.MUTATIONS)
    n = res["n"]
    grid = np.full((len(names), n), np.nan)
    for c in res["cells"]:
        grid[names.index(c["mutation"]), c["entry"]] = 1.0 if c["detected"] else 0.0
    from matplotlib.colors import ListedColormap

    cmap = ListedColormap([RED, GREEN])
    cmap.set_bad(GREY)
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    ax.imshow(np.ma.masked_invalid(grid), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(n), [f"{k}" for k in range(n)])
    ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.set_xlabel("target entry index (6-entry SYNTHETIC ledger)")
    detected = sum(c["detected"] for c in res["cells"])
    ax.set_title(
        f"Tamper campaign: {detected} of {len(res['cells'])} applicable cases rejected "
        "(green), grey = not applicable",
        loc="left",
        fontsize=9,
    )
    for c in res["cells"]:
        fe = c["failed_entry"]
        txt = fe[:6].lstrip("0") or "0" if fe else ""
        ax.text(
            c["entry"],
            names.index(c["mutation"]),
            txt,
            ha="center",
            va="center",
            color="white",
            fontsize=8,
        )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    _stamp(fig, "Cell text: entry named by verify_ledger as the first failure. Real runs.")
    fig.savefig(IMG / "tamper_campaign.png", dpi=130)
    plt.close(fig)


def fig_avalanche() -> None:
    d = campaigns.avalanche(2000, seed=0)
    (DATA / "avalanche.json").write_text(
        json.dumps({"trials": len(d), "seed": 0, "bits": d}) + "\n", encoding="utf-8"
    )
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    ax.hist(d, bins=range(min(d), max(d) + 2), color=BLUE, alpha=0.85)
    ax.axvline(128, color=RED, ls="--", label="128 (half of 256 bits)")
    ax.set_xlabel("differing bits in the 256-bit digest after flipping one input bit")
    ax.set_ylabel("count (2000 trials)")
    ax.set_title(
        f"Avalanche: mean {statistics.mean(d):.1f}, sd {statistics.pstdev(d):.1f}, "
        f"range {min(d)} to {max(d)}",
        loc="left",
        fontsize=9,
    )
    ax.legend(fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    _stamp(fig, "Input: canonical JSON of one SYNTHETIC ledger entry; seed 0.")
    fig.savefig(IMG / "avalanche.png", dpi=130)
    plt.close(fig)


def _dist_m(lat1, lon1, lat2, lon2) -> tuple[float, float]:
    """North-south and east-west displacement in metres (local spherical, R = 6371 km)."""
    r = 6_371_000.0
    dn = math.radians(lat2 - lat1) * r
    de = math.radians(lon2 - lon1) * r * math.cos(math.radians((lat1 + lat2) / 2))
    return abs(dn), abs(de)


def fig_coarsening() -> None:
    rng = random.Random(1)
    target = 1000.0
    lats = [0, 15, 30, 45, 60, 70, 80]
    rows = []
    for lat0 in lats:
        ns, ew = [], []
        for _ in range(2000):
            lat = lat0 + rng.uniform(-0.4, 0.4)
            lon = rng.uniform(-100.0, 100.0)
            loc = Location(latitude=lat, longitude=lon, precision_m=10.0)
            out, _ = coarsen_location(loc, target)
            dn, de = _dist_m(loc.latitude, loc.longitude, out.latitude, out.longitude)
            ns.append(dn)
            ew.append(de)
        rows.append(
            {
                "lat": lat0,
                "ns_max": max(ns),
                "ew_max": max(ew),
                "ns_p50": statistics.median(ns),
                "ew_p50": statistics.median(ew),
            }
        )
    (DATA / "coarsening.json").write_text(
        json.dumps(
            {"target_precision_m": target, "points_per_latitude": 2000, "seed": 1, "rows": rows},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    x = [r["lat"] for r in rows]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(x, [r["ns_max"] for r in rows], "o-", color=BLUE, label="north-south, max")
    ax.plot(x, [r["ew_max"] for r in rows], "s-", color=AMBER, label="east-west, max")
    ax.plot(x, [r["ew_p50"] for r in rows], "s:", color=AMBER, label="east-west, median")
    ax.axhline(target / 2, color="#777", ls="--", label="half the grid step (500 m)")
    ax.set_xlabel("latitude (degrees)")
    ax.set_ylabel("displacement by coarsen_location (m)")
    ax.set_title(
        "target_precision_m = 1000: both axes stay within half a cell at every latitude",
        loc="left",
        fontsize=9,
    )
    ax.legend(fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    _stamp(fig, "SYNTHETIC random points, 2000 per latitude band, seed 1. Real coarsen_location.")
    fig.savefig(IMG / "coarsening_latitude.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    fig_scaling()
    fig_tamper_matrix()
    fig_avalanche()
    fig_coarsening()
    print("done")
