"""Load and validate listing data from CSV."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

REQUIRED = (
    "id",
    "address",
    "city",
    "price",
    "beds",
    "baths",
    "sqft",
    "school_rating",
    "commute_min",
)


@dataclass(frozen=True)
class Listing:
    id: str
    address: str
    city: str
    price: float
    beds: int
    baths: float
    sqft: int
    school_rating: float  # 1 to 10
    commute_min: int  # minutes to the user's main destination

    @property
    def price_per_sqft(self) -> float:
        return self.price / self.sqft


def _parse_row(row: dict[str, str], line: int) -> Listing:
    try:
        listing = Listing(
            id=row["id"].strip(),
            address=row["address"].strip(),
            city=row["city"].strip(),
            price=float(row["price"]),
            beds=int(row["beds"]),
            baths=float(row["baths"]),
            sqft=int(row["sqft"]),
            school_rating=float(row["school_rating"]),
            commute_min=int(row["commute_min"]),
        )
    except (KeyError, ValueError) as exc:
        raise ValueError(f"line {line}: invalid listing ({exc})") from exc
    if not listing.id:
        raise ValueError(f"line {line}: empty id")
    if listing.price <= 0 or listing.sqft <= 0:
        raise ValueError(f"line {line}: price and sqft must be positive")
    if not 1 <= listing.school_rating <= 10:
        raise ValueError(f"line {line}: school_rating must be between 1 and 10")
    if listing.commute_min < 0 or listing.beds < 0 or listing.baths < 0:
        raise ValueError(f"line {line}: counts and commute cannot be negative")
    return listing


def load_listings(path: str | Path) -> list[Listing]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing columns: {', '.join(missing)}")
        listings = [_parse_row(row, i + 2) for i, row in enumerate(reader)]
    ids = [listing.id for listing in listings]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise ValueError(f"duplicate listing ids: {', '.join(dupes)}")
    return listings
