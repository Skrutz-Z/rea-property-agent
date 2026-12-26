"""A guard against searches that filter on protected characteristics.

In many jurisdictions, housing decisions may not use race, colour, religion, sex,
national origin, familial status, disability and similar attributes. This module
refuses such questions before any ranking happens. Preferences are a closed set of
property and commute features, so the scoring code cannot see anything else.
"""

from __future__ import annotations

import re


class FairHousingError(ValueError):
    """Raised when a request would use a protected characteristic."""


PROTECTED_TERMS = (
    "race",
    "racial",
    "white",
    "black",
    "asian",
    "hispanic",
    "latino",
    "latina",
    "african",
    "ethnic",
    "ethnicity",
    "colour",
    "color",
    "religion",
    "religious",
    "jewish",
    "muslim",
    "christian",
    "hindu",
    "sikh",
    "church",
    "mosque",
    "temple",
    "synagogue",
    "national origin",
    "nationality",
    "accent",
    "immigrant",
    "immigration",
    "citizen",
    "sex",
    "gender",
    "women only",
    "men only",
    "male",
    "female",
    "pregnan",
    "married",
    "marital",
    "single parent",
    "single women",
    "single men",
    "children",
    "kids",
    "child",
    "family status",
    "familial",
    "disabled",
    "disability",
    "wheelchair",
    "elderly",
    "aged",
    "senior",
    "retired",
    "neighborhood demographics",
)
_PATTERN = re.compile(r"\b(" + "|".join(re.escape(t) for t in PROTECTED_TERMS) + r")", re.I)


def check_question(question: str) -> None:
    """Raise FairHousingError if the question asks to use a protected characteristic."""
    match = _PATTERN.search(question)
    if match:
        raise FairHousingError(
            f"I can't use '{match.group(1)}' to search or rank homes. Housing decisions must not "
            "depend on protected characteristics. I can filter by price, beds, baths, size, "
            "school rating and commute."
        )
