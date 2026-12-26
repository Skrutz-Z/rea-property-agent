"""Generate fictional listings for demos and tests. Run: python examples/make_sample_listings.py"""

from __future__ import annotations

import csv
import random
from pathlib import Path

CITIES = ["Riverside", "Harbor Point", "Oakvale", "Mill Creek"]


def main() -> None:
    rng = random.Random(21)
    path = Path(__file__).parent / "listings.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "id",
                "address",
                "city",
                "price",
                "beds",
                "baths",
                "sqft",
                "school_rating",
                "commute_min",
            ]
        )
        for i in range(1, 41):
            beds = rng.randint(1, 5)
            sqft = beds * rng.randint(330, 420)
            price = round(sqft * rng.uniform(260, 480), -3)
            writer.writerow(
                [
                    str(i),
                    f"{rng.randint(10, 990)} Example Street",
                    rng.choice(CITIES),
                    int(price),
                    beds,
                    rng.choice([1, 1.5, 2, 2.5, 3]),
                    sqft,
                    round(rng.uniform(4, 10), 1),
                    rng.randint(8, 65),
                ]
            )
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
