"""Real-estate search: filters, explainable ranking, mortgage math and a fair-housing guard."""

from rea_agent.fair_housing import FairHousingError, check_question
from rea_agent.listings import Listing, load_listings
from rea_agent.mortgage import monthly_payment
from rea_agent.preferences import Preferences
from rea_agent.scoring import Ranked, rank

__all__ = [
    "FairHousingError",
    "Listing",
    "Preferences",
    "Ranked",
    "check_question",
    "load_listings",
    "monthly_payment",
    "rank",
]
__version__ = "0.1.0"
