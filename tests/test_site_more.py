"""Static site: escaping, banners, offline output."""

from datetime import UTC, datetime
from pathlib import Path

from koinon_schema import Assessment, Provenance, Quantity

from open_ledger import build_site, publish_assessments


def _a(bid: str, prov: Provenance) -> Assessment:
    return Assessment(
        building_id=bid,
        method_name="m",
        method_version="0.1.0",
        inputs={"x": prov},
        results={"r": Quantity(value=1.5, unit="1", provenance=prov)},
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_html_escapes_hostile_building_id(tmp_path: Path) -> None:
    publish_assessments(tmp_path / "l", [_a("<script>alert(1)</script>", Provenance.MEASURED)])
    index = build_site(tmp_path / "l", tmp_path / "s")
    for page in (index, tmp_path / "s" / "entries" / "000000.html"):
        text = page.read_text(encoding="utf-8")
        assert "<script>alert(1)" not in text
        assert "&lt;script&gt;" in text


def test_no_banner_for_measured_only(tmp_path: Path) -> None:
    publish_assessments(tmp_path / "l", [_a("B1", Provenance.MEASURED)])
    index = build_site(tmp_path / "l", tmp_path / "s")
    assert 'class="provenance-banner"' not in index.read_text(encoding="utf-8")


def test_mixed_ledger_banner_on_index_and_only_on_synthetic_entry(tmp_path: Path) -> None:
    publish_assessments(
        tmp_path / "l", [_a("B1", Provenance.MEASURED), _a("B2", Provenance.SYNTHETIC)]
    )
    index = build_site(tmp_path / "l", tmp_path / "s")
    assert 'class="provenance-banner"' in index.read_text(encoding="utf-8")
    e0 = (tmp_path / "s" / "entries" / "000000.html").read_text(encoding="utf-8")
    e1 = (tmp_path / "s" / "entries" / "000001.html").read_text(encoding="utf-8")
    assert 'class="provenance-banner"' not in e0
    assert 'class="provenance-banner"' in e1


def test_site_has_no_scripts_or_external_urls(tmp_path: Path) -> None:
    publish_assessments(tmp_path / "l", [_a("B1", Provenance.SYNTHETIC)])
    build_site(tmp_path / "l", tmp_path / "s")
    for page in (tmp_path / "s").rglob("*.html"):
        text = page.read_text(encoding="utf-8").lower()
        assert "<script" not in text
        assert "http://" not in text and "https://" not in text


def test_empty_ledger_renders_index(tmp_path: Path) -> None:
    (tmp_path / "l").mkdir()
    index = build_site(tmp_path / "l", tmp_path / "s")
    assert index.exists()
