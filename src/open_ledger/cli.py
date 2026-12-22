"""CLI for open-ledger."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from koinon_schema import Assessment

from open_ledger.ledger import publish_assessments, verify_ledger
from open_ledger.redact import redact_assessment
from open_ledger.site import build_site


def main(argv: list[str] | None = None) -> int:
    """Run the ``open-ledger`` command line interface.

    Subcommands are ``publish``, ``verify`` and ``site``.

    Parameters
    ----------
    argv : list of str, optional
        Arguments excluding the program name; defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        Exit code: 0 on success, 1 if verification fails, 2 if no ``--ids`` match the source.
    """
    parser = argparse.ArgumentParser(prog="open-ledger", description="Koinon publication ledger.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_pub = sub.add_parser("publish", help="Publish named Assessment records to the ledger.")
    p_pub.add_argument("source", type=Path, help="JSON file containing Assessment list or object.")
    p_pub.add_argument(
        "--ids",
        nargs="*",
        default=[],
        help="Explicit building_id values to publish (required, non-empty).",
    )
    p_pub.add_argument("--ledger", type=Path, required=True, help="Ledger directory path.")
    p_pub.add_argument(
        "--withhold-results",
        nargs="*",
        default=[],
        help="Result keys to withhold before publishing.",
    )
    p_pub.add_argument("--signing-key-id", type=str, default=None, help="Optional key identifier.")

    p_ver = sub.add_parser("verify", help="Verify ledger hash chain.")
    p_ver.add_argument("ledger", type=Path, help="Ledger directory path.")

    p_site = sub.add_parser("site", help="Build static HTML site from ledger.")
    p_site.add_argument("ledger", type=Path, help="Ledger directory path.")
    p_site.add_argument("--out", type=Path, required=True, help="Output HTML directory.")

    args = parser.parse_args(argv)

    if args.command == "publish":
        if not args.ids:
            print(
                "Error: publish requires explicit --ids; no default publish-all.", file=sys.stderr
            )
            return 2
        raw = json.loads(args.source.read_text(encoding="utf-8"))
        items = raw if isinstance(raw, list) else [raw]
        all_assessments = [Assessment.model_validate(item) for item in items]
        wanted = set(args.ids)
        selected = [a for a in all_assessments if a.building_id in wanted]
        if not selected:
            print("Error: none of the named --ids matched records in source.", file=sys.stderr)
            return 2

        to_publish: list[Assessment] = []
        red_map: dict[str, list[str]] = {}
        for a in selected:
            if args.withhold_results:
                red_a, notes = redact_assessment(a, withhold_results=args.withhold_results)
                to_publish.append(red_a)
                red_map[a.building_id] = notes
            else:
                to_publish.append(a)

        entries = publish_assessments(
            args.ledger,
            to_publish,
            redactions_by_id=red_map,
            signing_key_id=args.signing_key_id,
        )
        print(f"Published {len(entries)} entries to {args.ledger}")
        return 0

    if args.command == "verify":
        res = verify_ledger(args.ledger)
        if res.ok:
            print(f"VERIFIED: {res.entries_checked} entries.")
            return 0
        print(f"VERIFY FAILED ({res.failed_entry}): {res.error}", file=sys.stderr)
        return 1

    if args.command == "site":
        idx = build_site(args.ledger, args.out)
        print(f"Built site: {idx}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
