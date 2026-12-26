"""Standard fixed-rate mortgage payment."""

from __future__ import annotations


def monthly_payment(price: float, down_pct: float, annual_rate_pct: float, years: int) -> float:
    """Principal and interest per month for a fixed-rate loan."""
    if price <= 0 or years <= 0:
        raise ValueError("price and years must be positive")
    if not 0 <= down_pct < 100:
        raise ValueError("down payment must be between 0 and 100 percent")
    if annual_rate_pct < 0:
        raise ValueError("interest rate cannot be negative")
    principal = price * (1 - down_pct / 100)
    n = years * 12
    r = annual_rate_pct / 100 / 12
    if r == 0:
        return principal / n
    return principal * r / (1 - (1 + r) ** -n)
