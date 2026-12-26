"""Hard filters first, then a weighted score where every point can be explained."""

from __future__ import annotations

from dataclasses import dataclass

from rea_agent.listings import Listing
from rea_agent.preferences import Preferences

FACTORS = ("value", "school", "commute", "space")


@dataclass(frozen=True)
class Ranked:
    listing: Listing
    score: float  # 0 to 100
    contributions: dict[str, float]  # points each factor added, summing to score

    def explain(self) -> str:
        parts = sorted(self.contributions.items(), key=lambda kv: kv[1], reverse=True)
        return "; ".join(f"{name} {points:.1f} pts" for name, points in parts)


def passes_filters(listing: Listing, prefs: Preferences) -> bool:
    return (
        listing.price <= prefs.max_price
        and listing.beds >= prefs.min_beds
        and listing.baths >= prefs.min_baths
        and listing.sqft >= prefs.min_sqft
        and listing.commute_min <= prefs.max_commute_min
        and listing.school_rating >= prefs.min_school_rating
        and (not prefs.cities or listing.city in prefs.cities)
    )


def _scale(value: float, low: float, high: float, higher_is_better: bool) -> float:
    if high == low:
        return 1.0
    fraction = (value - low) / (high - low)
    return fraction if higher_is_better else 1 - fraction


def rank(listings: list[Listing], prefs: Preferences) -> list[Ranked]:
    candidates = [listing for listing in listings if passes_filters(listing, prefs)]
    if not candidates:
        return []

    def bounds(values):
        return min(values), max(values)

    ppsf_lo, ppsf_hi = bounds([listing.price_per_sqft for listing in candidates])
    com_lo, com_hi = bounds([listing.commute_min for listing in candidates])
    sqft_lo, sqft_hi = bounds([listing.sqft for listing in candidates])
    weights = prefs.normalised_weights()

    ranked = []
    for listing in candidates:
        fractions = {
            "value": _scale(listing.price_per_sqft, ppsf_lo, ppsf_hi, higher_is_better=False),
            "school": listing.school_rating / 10,
            "commute": _scale(listing.commute_min, com_lo, com_hi, higher_is_better=False),
            "space": _scale(listing.sqft, sqft_lo, sqft_hi, higher_is_better=True),
        }
        contributions = {f: round(100 * weights[f] * fractions[f], 2) for f in FACTORS}
        ranked.append(Ranked(listing, round(sum(contributions.values()), 2), contributions))

    ranked.sort(key=lambda r: (-r.score, r.listing.price, r.listing.id))
    return ranked
