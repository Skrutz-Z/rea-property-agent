"""The closed set of features a search may use."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Preferences:
    max_price: float = float("inf")
    min_beds: int = 0
    min_baths: float = 0
    min_sqft: int = 0
    max_commute_min: int = 10_000
    min_school_rating: float = 0
    cities: tuple[str, ...] = ()
    # Relative importance of each ranking factor. Normalised to sum to 1.
    weights: dict[str, float] = field(
        default_factory=lambda: {
            "value": 0.30,
            "school": 0.25,
            "commute": 0.25,
            "space": 0.20,
        }
    )

    def __post_init__(self):
        if self.max_price <= 0:
            raise ValueError("max_price must be positive")
        if any(w < 0 for w in self.weights.values()):
            raise ValueError("weights cannot be negative")
        if set(self.weights) != {"value", "school", "commute", "space"}:
            raise ValueError("weights must cover value, school, commute and space")
        if sum(self.weights.values()) <= 0:
            raise ValueError("at least one weight must be positive")

    def normalised_weights(self) -> dict[str, float]:
        total = sum(self.weights.values())
        return {k: v / total for k, v in self.weights.items()}
