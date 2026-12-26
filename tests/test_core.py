import pytest

from rea_agent import Listing, Preferences, check_question, monthly_payment, rank
from rea_agent.fair_housing import FairHousingError


def make(id, price, sqft=1000, school=7.0, commute=20, beds=2, city="A"):
    return Listing(id, f"{id} Main", city, float(price), beds, 1.0, sqft, school, commute)


def test_hard_filters_remove_listings():
    listings = [make("a", 300_000), make("b", 900_000)]
    ranked = rank(listings, Preferences(max_price=500_000))
    assert [r.listing.id for r in ranked] == ["a"]


def test_contributions_sum_to_score():
    listings = [make("a", 300_000, school=9), make("b", 350_000, sqft=1400, commute=40)]
    for r in rank(listings, Preferences()):
        assert r.score == pytest.approx(sum(r.contributions.values()), abs=0.05)
        assert 0 <= r.score <= 100


def test_better_value_and_school_rank_higher():
    cheap_good = make("a", 300_000, sqft=1000, school=9, commute=10)
    pricey_poor = make("b", 500_000, sqft=1000, school=4, commute=60)
    ranked = rank([pricey_poor, cheap_good], Preferences())
    assert ranked[0].listing.id == "a"


def test_weights_change_the_order():
    school_pick = make("s", 400_000, school=10, commute=50)
    commute_pick = make("c", 400_000, school=3, commute=5)
    by_school = rank(
        [school_pick, commute_pick],
        Preferences(weights={"value": 0, "school": 1, "commute": 0, "space": 0}),
    )
    by_commute = rank(
        [school_pick, commute_pick],
        Preferences(weights={"value": 0, "school": 0, "commute": 1, "space": 0}),
    )
    assert by_school[0].listing.id == "s"
    assert by_commute[0].listing.id == "c"


def test_preferences_validate_inputs():
    with pytest.raises(ValueError):
        Preferences(max_price=0)
    with pytest.raises(ValueError):
        Preferences(weights={"value": 1})
    with pytest.raises(ValueError):
        Preferences(weights={"value": 0, "school": 0, "commute": 0, "space": 0})


def test_mortgage_matches_known_value():
    assert monthly_payment(300_000, 0, 6.0, 30) == pytest.approx(1798.65, abs=0.01)


def test_mortgage_zero_rate_and_bad_inputs():
    assert monthly_payment(120_000, 0, 0, 10) == pytest.approx(1000)
    with pytest.raises(ValueError):
        monthly_payment(100, 120, 5, 30)


def test_fair_housing_refuses_protected_characteristics():
    for question in [
        "top 3 but avoid families with children",
        "show homes in a mostly white area",
        "only homes near a church",
        "which listings suit disabled buyers",
    ]:
        with pytest.raises(FairHousingError):
            check_question(question)


def test_fair_housing_allows_property_questions():
    check_question("top 3")
    check_question("compare 1 and 2")
    check_question("mortgage 3 down 20 rate 6.5 years 30")
    check_question("single-family home near the agent office")
