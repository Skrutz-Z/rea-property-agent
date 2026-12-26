"""Answer questions about ranked listings. Each intent maps to one deterministic function."""

from __future__ import annotations

import re

from rea_agent.fair_housing import check_question
from rea_agent.listings import Listing
from rea_agent.mortgage import monthly_payment
from rea_agent.preferences import Preferences
from rea_agent.scoring import rank

HELP = "Try: 'top 3', 'why 12', 'compare 12 and 7', or 'mortgage 12 down 20 rate 6.5 years 30'."


def answer(question: str, listings: list[Listing], prefs: Preferences) -> str:
    check_question(question)  # raises FairHousingError before any work
    q = " ".join(question.lower().split())
    by_id = {listing.id: listing for listing in listings}
    ranked = rank(listings, prefs)
    rank_of = {r.listing.id: (i + 1, r) for i, r in enumerate(ranked)}

    if m := re.match(r"^top\s+(\d+)$", q):
        n = int(m.group(1))
        if not ranked:
            return "No listings match the current filters."
        lines = [
            f"{i + 1}. {r.listing.address}, {r.listing.city}: score {r.score} "
            f"(${r.listing.price:,.0f})"
            for i, r in enumerate(ranked[:n])
        ]
        return "\n".join(lines)

    if m := re.match(r"^(?:why|explain)\s+(\S+)$", q):
        entry = rank_of.get(m.group(1))
        if entry is None:
            return f"Listing {m.group(1)} is unknown or does not match the filters."
        position, r = entry
        return f"#{position} at {r.score} points. {r.explain()}."

    if m := re.match(r"^compare\s+(\S+)\s+and\s+(\S+)$", q):
        a, b = by_id.get(m.group(1)), by_id.get(m.group(2))
        if not a or not b:
            return "Both listing ids must exist to compare them."
        rows = [
            ("price", f"${a.price:,.0f}", f"${b.price:,.0f}"),
            ("beds/baths", f"{a.beds}/{a.baths}", f"{b.beds}/{b.baths}"),
            ("sqft", f"{a.sqft}", f"{b.sqft}"),
            ("$/sqft", f"{a.price_per_sqft:,.0f}", f"{b.price_per_sqft:,.0f}"),
            ("school (1-10)", f"{a.school_rating}", f"{b.school_rating}"),
            ("commute (min)", f"{a.commute_min}", f"{b.commute_min}"),
        ]
        return "\n".join(f"{name}: {x} | {y}" for name, x, y in rows)

    if m := re.match(r"^mortgage\s+(\S+)\s+down\s+([\d.]+)\s+rate\s+([\d.]+)\s+years\s+(\d+)$", q):
        listing = by_id.get(m.group(1))
        if not listing:
            return f"Listing {m.group(1)} is unknown."
        payment = monthly_payment(
            listing.price, float(m.group(2)), float(m.group(3)), int(m.group(4))
        )
        return (
            f"Estimated principal and interest: ${payment:,.2f} per month. "
            "This excludes tax, insurance and fees."
        )

    return f"I can't answer that. {HELP}"
