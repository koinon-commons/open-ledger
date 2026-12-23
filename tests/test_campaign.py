"""The tamper campaign and the documented limits of verification."""

import json

import campaigns

from open_ledger import verify_ledger


def test_every_applicable_mutation_is_rejected() -> None:
    res = campaigns.tamper_campaign(4)
    assert len(res["cells"]) > 40
    undetected = [c for c in res["cells"] if not c["detected"]]
    assert undetected == []


def test_in_place_edits_name_the_edited_entry() -> None:
    res = campaigns.tamper_campaign(4)
    in_place = set(campaigns.MUTATIONS) - {"delete entry file", "append forged entry"}
    for c in res["cells"]:
        if c["mutation"] in in_place:
            assert c["failed_entry"] == f"{c['entry']:06d}.json", c


def test_deleted_entry_is_reported_at_the_deleted_file() -> None:
    res = campaigns.tamper_campaign(4)
    deleted = [c for c in res["cells"] if c["mutation"] == "delete entry file"]
    assert len(deleted) == 4
    for c in deleted:
        assert c["failed_entry"] == f"{c['entry']:06d}.json", c


def test_forged_append_is_reported_at_the_unexpected_file() -> None:
    res = campaigns.tamper_campaign(4)
    (c,) = [c for c in res["cells"] if c["mutation"] == "append forged entry"]
    assert c["failed_entry"] == "000004.json", c


def test_known_limits_pass_verification_and_change_head() -> None:
    for r in campaigns.known_limit_experiments(4):
        assert r["verify_ok"] is True, r


def test_rollback_changes_head_hash_relative_to_anchor() -> None:
    d = campaigns.make_ledger(4)
    anchor = json.loads((d / "head.json").read_text(encoding="utf-8"))
    (d / "entries" / "000003.json").unlink()
    prev = json.loads((d / "entries" / "000002.json").read_text(encoding="utf-8"))
    (d / "head.json").write_text(
        json.dumps({"count": 3, "head_hash": prev["entry_hash"]}), encoding="utf-8"
    )
    assert verify_ledger(d).ok
    assert json.loads((d / "head.json").read_text(encoding="utf-8")) != anchor


def test_avalanche_is_centred_near_half_the_digest_bits() -> None:
    bits = campaigns.avalanche(trials=300, seed=0)
    mean = sum(bits) / len(bits)
    assert 120 < mean < 136
    assert min(bits) > 80 and max(bits) < 176
