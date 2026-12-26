"""Command-line interface.

Exit codes: 0 success, 2 no answer (filters or unanswerable question), 3 invalid input,
4 fair-housing refusal.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rea_agent.agent import answer
from rea_agent.fair_housing import FairHousingError
from rea_agent.listings import load_listings
from rea_agent.preferences import Preferences
from rea_agent.scoring import rank


def _add_filters(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--max-price", type=float, default=float("inf"))
    parser.add_argument("--min-beds", type=int, default=0)
    parser.add_argument("--min-baths", type=float, default=0)
    parser.add_argument("--min-sqft", type=int, default=0)
    parser.add_argument("--max-commute", type=int, default=10_000, help="minutes")
    parser.add_argument("--min-school", type=float, default=0)
    parser.add_argument("--city", action="append", default=[], help="repeatable")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rea-agent", description="Search and rank listings.")
    sub = parser.add_subparsers(dest="command", required=True)
    rk = sub.add_parser("rank", help="filter and rank listings")
    _add_filters(rk)
    rk.add_argument("--top", type=int, default=5)
    ask = sub.add_parser("ask", help="ask a question about the ranked listings")
    _add_filters(ask)
    ask.add_argument("question")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        listings = load_listings(args.csv)
        prefs = Preferences(
            max_price=args.max_price,
            min_beds=args.min_beds,
            min_baths=args.min_baths,
            min_sqft=args.min_sqft,
            max_commute_min=args.max_commute,
            min_school_rating=args.min_school,
            cities=tuple(args.city),
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 3

    if args.command == "rank":
        ranked = rank(listings, prefs)
        if not ranked:
            print("No listings match the filters.")
            return 2
        for i, r in enumerate(ranked[: args.top], start=1):
            listing = r.listing
            print(
                f"{i}. {listing.address}, {listing.city}  ${listing.price:,.0f}  {listing.beds} bd  score {r.score}"
            )
            print(f"   {r.explain()}")
        return 0

    try:
        print(answer(args.question, listings, prefs))
    except FairHousingError as exc:
        print(str(exc))
        return 4
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
