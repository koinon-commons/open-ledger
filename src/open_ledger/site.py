"""Static HTML site generator for open-ledger."""

from __future__ import annotations

import html
from pathlib import Path

from koinon_schema import Provenance, combine, requires_banner

from open_ledger.ledger import load_entries

_CSS = """
body {
  font-family: system-ui, sans-serif;
  max-width: 960px;
  margin: 2rem auto;
  padding: 0 1rem;
  color: #1f2933;
}
table { border-collapse: collapse; width: 100%; margin: 1rem 0; }
th, td { border: 1px solid #cbd2d9; padding: 0.5rem; text-align: left; }
th { background: #f0f4f8; }
.provenance-banner {
  background: #fff3cd;
  border: 2px solid #d97706;
  padding: 0.75rem 1rem;
  margin-bottom: 1.5rem;
  font-weight: 600;
}
""".strip()


def _banner_html(prov: Provenance) -> str:
    """Return the warning banner HTML for ``prov``, or an empty string if none is needed."""
    if not requires_banner(prov):
        return ""
    return (
        '<div class="provenance-banner">'
        f"PROVENANCE NOTICE ({html.escape(prov.value)}): "
        "This publication includes synthetic or illustrative entries."
        "</div>"
    )


def build_site(ledger_dir: Path, out_dir: Path) -> Path:
    """Render the ledger as a static offline HTML site.

    Writes ``index.html`` plus one ``entries/NNNNNN.html`` per entry. All text from entries is
    HTML-escaped. A provenance banner is added to any entry whose overall provenance requires
    one and to the index if the combined provenance does. The site does not re-verify the
    chain; run :func:`open_ledger.ledger.verify_ledger` first.

    Parameters
    ----------
    ledger_dir : Path
        Ledger directory to read.
    out_dir : Path
        Output directory, created if needed.

    Returns
    -------
    Path
        Path of the written ``index.html``.
    """
    entries = load_entries(ledger_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    e_dir = out_dir / "entries"
    e_dir.mkdir(parents=True, exist_ok=True)

    provs = [
        e.assessment.overall_provenance
        for e in entries
        if e.assessment.overall_provenance is not None
    ]
    site_prov = combine(provs) if provs else Provenance.MEASURED
    site_banner = _banner_html(site_prov)

    rows: list[str] = []
    for entry in entries:
        a = entry.assessment
        prov = a.overall_provenance or Provenance.ASSUMED
        fname = f"{entry.index:06d}.html"
        red_txt = ", ".join(entry.redactions) if entry.redactions else "None"
        rows.append(
            f'<tr><td><a href="entries/{fname}">{entry.index:06d}</a></td>'
            f"<td>{html.escape(a.building_id)}</td>"
            f"<td>{html.escape(a.method_name)}</td>"
            f"<td>{html.escape(prov.value)}</td>"
            f"<td>{html.escape(red_txt)}</td>"
            f"<td><code>{html.escape(entry.entry_hash[:12])}</code></td></tr>"
        )

        entry_banner = _banner_html(prov)
        res_rows = "".join(
            f"<tr><td>{html.escape(k)}</td><td>{q.value:.5f}</td>"
            f"<td>{html.escape(q.unit)}</td><td>{html.escape(q.provenance.value)}</td></tr>"
            for k, q in a.results.items()
        )
        entry_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Ledger Entry {entry.index:06d}</title>
  <style>{_CSS}</style>
</head>
<body>
{entry_banner}
<p><a href="../index.html">&larr; Ledger Index</a></p>
<h1>Ledger Entry {entry.index:06d} ({html.escape(a.building_id)})</h1>
<p><strong>Signature:</strong> {html.escape(entry.signature_status)} |
<strong>Redactions:</strong> {html.escape(red_txt)}</p>
<p><strong>Entry Hash:</strong> <code>{html.escape(entry.entry_hash)}</code></p>
<p><strong>Previous Hash:</strong> <code>{html.escape(entry.prev_hash)}</code></p>
<table>
<thead><tr><th>Result</th><th>Value</th><th>Unit</th><th>Provenance</th></tr></thead>
<tbody>{res_rows}</tbody>
</table>
</body>
</html>
"""
        (e_dir / fname).write_text(entry_html, encoding="utf-8")

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Koinon Open Ledger</title><style>{_CSS}</style></head>
<body>
{site_banner}
<h1>Koinon Open Ledger</h1>
<p>Append-only hash-chained publication record. Unsigned unless noted per entry.</p>
<table>
<thead><tr>
  <th>Entry</th><th>Building</th><th>Method</th>
  <th>Provenance</th><th>Redactions</th><th>Hash</th>
</tr></thead>
<tbody>{"".join(rows)}</tbody>
</table>
</body>
</html>
"""
    index_path = out_dir / "index.html"
    index_path.write_text(index_html, encoding="utf-8")
    return index_path
